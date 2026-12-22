
import os
import httpx

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

TELEGRAM_API_URL = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"


async def send_telegram_notification(review: str, sentiment: str):

    if not BOT_TOKEN or not CHAT_ID:
        raise RuntimeError("Telegram configuration is missing")

    sentiment = sentiment.lower()

    # Notification formatting
    emojis = {
        "positive": "🟢",
        "negative": "🔴",
        "neutral": "🟡"
    }

    emoji = emojis.get(sentiment, "📩")

    message = (
        f"{emoji} CUSTOMER FEEDBACK ALERT\n\n"
        f"Sentiment: {sentiment.upper()}\n\n"
        f"Customer Review:\n{review}"
    )

    payload = {
        "chat_id": CHAT_ID,
        "text": message
    }

    async with httpx.AsyncClient(timeout=10) as client:

        response = await client.post(
            TELEGRAM_API_URL,
            json=payload
        )

        response.raise_for_status()

        result = response.json()

        if not result.get("ok"):
            raise RuntimeError(
                f"Telegram API error: {result}"
            )

        return result
