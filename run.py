from app import create_app
from app.config import preferred_port


app = create_app()


if __name__ == "__main__":
    port = preferred_port()
    print(f"Secure SDLC Validator running at http://127.0.0.1:{port}")
    app.run(debug=False, host="127.0.0.1", port=port)
