"""Customer Feedback Analysis web app.

Run `python app.py` to serve everything on one port (8000 by default):
    /          web page (Flask)
    /predict   existing prediction API (FastAPI, src/api/app.py)
    /docs      API documentation (FastAPI)

The Flask page gets its predictions from the FastAPI endpoint:
    POST /predict   {"text": "..."}
    -> {"review": "...", "sentiment": "positive|negative|neutral", "message": "..."}
"""

import os

import requests
from flask import Flask, jsonify, render_template, request

PORT = int(os.getenv("PORT", "8000"))
FASTAPI_URL = f"http://127.0.0.1:{PORT}"
API_TIMEOUT_SECONDS = float(os.getenv("API_TIMEOUT_SECONDS", "15"))

VALID_SENTIMENTS = {"positive", "negative", "neutral"}

app = Flask(__name__)


class SentimentAPIError(Exception):
    """A backend failure, with a message that is safe to show to the user."""

    def __init__(self, message, status_code=502):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def predict_sentiment(text):
    """Return the sentiment predicted by the FastAPI backend for `text`."""
    try:
        response = requests.post(
            f"{FASTAPI_URL}/predict",
            json={"text": text},
            timeout=API_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        sentiment = str(response.json()["sentiment"]).lower()
    except requests.ConnectionError as exc:  # includes connection timeouts
        raise SentimentAPIError(
            "The sentiment service is unavailable right now. "
            "Please make sure it is running and try again.",
            503,
        ) from exc
    except requests.Timeout as exc:
        raise SentimentAPIError(
            "The sentiment service took too long to respond. Please try again.", 504
        ) from exc
    except requests.HTTPError as exc:
        raise SentimentAPIError(
            "The sentiment service could not process this feedback. Please try again."
        ) from exc
    except (ValueError, KeyError, TypeError) as exc:
        raise SentimentAPIError(
            "The sentiment service returned an unexpected response."
        ) from exc

    if sentiment not in VALID_SENTIMENTS:
        raise SentimentAPIError("The sentiment service returned an unexpected response.")
    return sentiment


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/analyze")
def analyze():
    data = request.get_json(silent=True)
    text = data.get("text") if isinstance(data, dict) else None

    if not isinstance(text, str) or not text.strip():
        return jsonify(error="Please enter some customer feedback first."), 400

    try:
        return jsonify(sentiment=predict_sentiment(text.strip()))
    except SentimentAPIError as exc:
        app.logger.warning("Prediction failed: %r", exc.__cause__ or exc)
        return jsonify(error=exc.message), exc.status_code


def main():
    """Serve the FastAPI backend and this Flask page from a single server."""
    # Imported here because loading the API also loads the trained model.
    import uvicorn
    from a2wsgi import WSGIMiddleware

    from src.api.app import app as api

    # FastAPI's own routes match first; everything else goes to Flask.
    api.mount("/", WSGIMiddleware(app))
    uvicorn.run(api, host="127.0.0.1", port=PORT)


if __name__ == "__main__":
    main()
