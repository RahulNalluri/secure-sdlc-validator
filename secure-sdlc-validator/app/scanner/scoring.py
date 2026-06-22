DEDUCTIONS = {
    "Critical": 25,
    "High": 15,
    "Medium": 10,
    "Low": 5,
}


def calculate_score(findings):
    score = 100
    for finding in findings:
        score -= DEDUCTIONS.get(finding.get("severity", "Low"), 5)
    return max(score, 0)


def status_from_score(score):
    if score >= 80:
        return "Passed"
    if score >= 50:
        return "Warning"
    return "Failed"


def decision_from_score(score):
    if score >= 80:
        return "Ready for deployment review"
    if score >= 50:
        return "Deploy only after reviewing warnings"
    return "Not ready for deployment"


def summarize_checks(findings, categories, assessed_categories=None):
    assessed = set(assessed_categories or categories)
    checks = []
    for category in categories:
        if category not in assessed:
            checks.append({
                "name": category,
                "status": "Skipped",
                "severity": "Low",
                "evidence": "This checkpoint cannot be assessed from the supplied target.",
                "recommendation": "Use the matching scan type or connect a specialist control for this checkpoint.",
            })
            continue

        category_findings = [item for item in findings if item["category"] == category]
        if not category_findings:
            checks.append({
                "name": category,
                "status": "Passed",
                "severity": "Low",
                "evidence": "No matching issues were detected by the enabled rules.",
                "recommendation": "No issues detected for this checkpoint.",
            })
            continue

        highest = max(category_findings, key=lambda item: DEDUCTIONS.get(item["severity"], 5))
        status = "Failed" if highest["severity"] in ("Critical", "High") else "Warning"
        checks.append({
            "name": category,
            "status": status,
            "severity": highest["severity"],
            "evidence": highest.get("evidence", highest.get("location", "")),
            "recommendation": highest["recommendation"],
        })
    return checks
