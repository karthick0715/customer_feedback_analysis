
import pandas as pd
import joblib

from sklearn.metrics import (
    classification_report,
    confusion_matrix
)

from sklearn.model_selection import train_test_split

# Load dataset
df = pd.read_csv("data/processed/cleaned_reviews.csv")

# Remove missing and empty values
df = df.dropna(subset=["clean_review", "sentiment"])

df["clean_review"] = df["clean_review"].astype(str)

df = df[df["clean_review"].str.strip() != ""]

print("Dataset Shape:", df.shape)

# Load trained model and vectorizer
model = joblib.load("models/sentiment_model.pkl")

vectorizer = joblib.load("models/tfidf_vectorizer.pkl")

# Separate features and target
X = df["clean_review"]
y = df["sentiment"]

# Use the same split settings as training
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Transform test data
X_test = vectorizer.transform(X_test)

# Predict
predictions = model.predict(X_test)

# Classification report
print("\nClassification Report:")

print(
    classification_report(
        y_test,
        predictions
    )
)

# Confusion matrix
labels = ["negative", "neutral", "positive"]

cm = confusion_matrix(
    y_test,
    predictions,
    labels=labels
)

cm_table = pd.DataFrame(
    cm,
    index=["actual_negative", "actual_neutral", "actual_positive"],
    columns=["pred_negative", "pred_neutral", "pred_positive"]
)

print("\nConfusion Matrix:")
print(cm_table)
