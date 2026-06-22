import ipaddress
import socket
from urllib.parse import urljoin, urlparse

import requests

from .scoring import calculate_score, status_from_score, summarize_checks


SECURITY_HEADERS = {
    "Strict-Transport-Security": "Medium",
    "Content-Security-Policy": "Medium",
    "X-Frame-Options": "Low",
    "X-Content-Type-Options": "Low",
    "Referrer-Policy": "Low",
    "Permissions-Policy": "Low",
}
SCAN_CATEGORIES = ["Secure Coding", "Dependency Scan", "Authentication", "Authorization", "API Security", "Vulnerability Scan"]
ASSESSED_CATEGORIES = {"API Security", "Vulnerability Scan"}
MAX_REDIRECTS = 3


def _validate_target(url, allow_private_targets=False):
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Enter a valid API URL beginning with http:// or https://.")
    if parsed.username or parsed.password:
        raise ValueError("API URLs containing credentials are not allowed.")

    try:
        addresses = {item[4][0] for item in socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM)}
    except socket.gaierror as exc:
        raise ValueError("The API hostname could not be resolved.") from exc

    if not allow_private_targets:
        for address in addresses:
            ip = ipaddress.ip_address(address)
            if not ip.is_global:
                raise ValueError("Private, loopback, link-local, and reserved API targets are blocked by default.")
    return parsed


def _request_with_safe_redirects(url, allow_private_targets):
    current_url = url
    with requests.Session() as session:
        session.headers["User-Agent"] = "Secure-SDLC-Validator/1.0"
        for _ in range(MAX_REDIRECTS + 1):
            _validate_target(current_url, allow_private_targets)
            response = session.get(current_url, timeout=(3, 8), allow_redirects=False, stream=True)
            if response.is_redirect or response.is_permanent_redirect:
                location = response.headers.get("Location")
                response.close()
                if not location:
                    raise ValueError("The API returned a redirect without a destination.")
                current_url = urljoin(current_url, location)
                continue
            return response
    raise ValueError(f"The API exceeded the {MAX_REDIRECTS}-redirect safety limit.")


def _finding(title, severity, location, evidence, explanation, recommendation, category="API Security"):
    return {
        "category": category,
        "title": title,
        "severity": severity,
        "location": location,
        "evidence": evidence,
        "explanation": explanation,
        "recommendation": recommendation,
    }


def scan_api(url, allow_private_targets=False):
    parsed = _validate_target(url, allow_private_targets)
    try:
        response = _request_with_safe_redirects(url, allow_private_targets)
    except requests.RequestException as exc:
        raise ValueError(f"Unable to reach API URL: {exc}") from exc

    findings = []
    final_url = response.url
    final_parsed = urlparse(final_url)
    if response.status_code >= 500:
        findings.append(_finding(
            f"Server error returned: {response.status_code}", "High", final_url, f"HTTP {response.status_code}",
            "The endpoint returned a server-side error during the readiness scan.",
            "Review server logs and fix failing API behavior before deployment.",
        ))
    elif response.status_code >= 400:
        findings.append(_finding(
            f"Client error returned: {response.status_code}", "Medium", final_url, f"HTTP {response.status_code}",
            "The endpoint returned an error response; this may be expected for a protected endpoint.",
            "Confirm the endpoint, authentication requirements, and expected response contract.",
        ))

    for header, severity in SECURITY_HEADERS.items():
        if header == "Strict-Transport-Security" and final_parsed.scheme != "https":
            continue
        if header not in response.headers:
            findings.append(_finding(
                f"Missing security header: {header}", severity, final_parsed.netloc, f"{header} was absent from the response.",
                f"The API response does not include the {header} header.",
                f"Configure the application or reverse proxy to send {header}.",
            ))

    server = response.headers.get("Server")
    if server:
        findings.append(_finding(
            "Server header exposes technology", "Low", final_parsed.netloc, f"Server: {server[:120]}",
            "Technology disclosure can help attackers tailor reconnaissance.",
            "Suppress product versions and unnecessary technology details in public response headers.", "Vulnerability Scan",
        ))

    if parsed.scheme == "http" or final_parsed.scheme == "http":
        findings.append(_finding(
            "API is not using HTTPS", "High", final_url, "The effective URL uses plaintext HTTP.",
            "Traffic to this endpoint is not protected by TLS.",
            "Use HTTPS with a valid certificate for production APIs.",
        ))

    response.close()
    score = calculate_score(findings)
    return {
        "scan_name": final_parsed.netloc,
        "scan_type": "API Scan",
        "score": score,
        "status": status_from_score(score),
        "findings": findings,
        "checks": summarize_checks(findings, SCAN_CATEGORIES, ASSESSED_CATEGORIES),
        "metadata": {"status_code": response.status_code, "final_url": final_url},
    }
