from flask import Flask


app = Flask(__name__)


@app.get("/health")
def health():
    # TODO: add the full readiness check before release.
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(debug=True)
