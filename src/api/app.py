
from fastapi import FastAPI, BackgroundTasks
from pydantic import BaseModel
import joblib

from src.data.preprocess import clean_text
from src.services.telegram_service import send_telegram_notification

app = FastAPI()

# Load trained model and TF-IDF vectorizer
model = joblib.load("models/sentiment_model.pkl")
vectorizer = joblib.load("models/tfidf_vectorizer.pkl")


class Review(BaseModel):
    text: str


@app.post("/predict")
def predict(review: Review, background_tasks: BackgroundTasks):

    # Step 1: Clean customer review
    cleaned_review = clean_text(review.text)

    # Step 2: Convert text into TF-IDF features
    X = vectorizer.transform([cleaned_review])

    # Step 3: Predict sentiment
    sentiment = model.predict(X)[0]

    # Step 4: Schedule Telegram notification
    background_tasks.add_task(
        send_telegram_notification,
        review.text,
        str(sentiment)
    )

    # Step 5: Return prediction response
    return {
        "review": review.text,
        "sentiment": str(sentiment),
        "message": "Prediction completed. Telegram notification scheduled."
    }
