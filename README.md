# Customer Feedback Analysis

A web page that predicts whether customer feedback is Positive, Negative or
Neutral. One command runs both the web page (Flask) and the prediction API
(FastAPI) on port 8000.

Run all commands in PowerShell from this folder.

## Install (first time only)

```powershell
.\env\Scripts\python.exe -m pip install -r requirements.txt
```

## Run

```powershell
.\env\Scripts\python.exe app.py
```

Wait for "Application startup complete", then open <http://127.0.0.1:8000>.
Press `Ctrl+C` to stop.

| Address | What it is |
| --- | --- |
| `http://127.0.0.1:8000/` | Web page |
| `http://127.0.0.1:8000/predict` | Prediction API (POST) |
| `http://127.0.0.1:8000/docs` | API documentation |

**Every analysis also sends the feedback text to Telegram**, using the bot and
chat configured in `.env`.

## Try each sentiment

| Feedback | Prediction |
| --- | --- |
| The product is excellent and delivery was fast. I love it! | Positive |
| Terrible quality. It broke after one day and support was awful. | Negative |
| I use it at home and at work. | Neutral |

## Settings (optional)

Set these environment variables before running the app.

| Variable | Default | Purpose |
| --- | --- | --- |
| `PORT` | `8000` | Port of the app |
| `API_TIMEOUT_SECONDS` | `15` | How long to wait for a prediction |
