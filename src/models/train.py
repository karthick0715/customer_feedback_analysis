
import pandas as pd
import joblib
import os

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report

# Load dataset
df = pd.read_csv("data/processed/cleaned_reviews.csv")

print("Dataset Loaded:", df.shape)

# Remove missing values
df = df.dropna(subset=["clean_review", "sentiment"])

# Remove empty reviews
df["clean_review"] = df["clean_review"].astype(str)
df = df[df["clean_review"].str.strip() != ""]

print("Dataset After Cleaning:", df.shape)

# Features and target
X = df["clean_review"]
y = df["sentiment"]

# Split dataset FIRST
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Initialize TF-IDF
vectorizer = TfidfVectorizer(
    max_features=10000,
    ngram_range=(1, 2)
)

# Fit only on training data
X_train = vectorizer.fit_transform(X_train)

# Transform test data
X_test = vectorizer.transform(X_test)

# Initialize model
model = LogisticRegression(
    class_weight="balanced",
    max_iter=1000
)

# Train model
model.fit(X_train, y_train)

# Evaluate model
y_pred = model.predict(X_test)

print("Accuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

# Create models directory
os.makedirs("models", exist_ok=True)

# Save model and vectorizer
joblib.dump(model, "models/sentiment_model.pkl")
joblib.dump(vectorizer, "models/tfidf_vectorizer.pkl")

print("\nTraining Completed Successfully!")
