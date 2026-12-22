
import pandas as pd
import joblib
import os

from sklearn.feature_extraction.text import TfidfVectorizer

df = pd.read_csv("data/processed/cleaned_reviews.csv")

# Check missing values
print("Missing values:", df["clean_review"].isnull().sum())

# Remove missing reviews
df = df.dropna(subset=["clean_review"])

# Remove empty reviews
df = df[df["clean_review"].str.strip() != ""]

# Initialize TF-IDF
vectorizer = TfidfVectorizer(
    max_features=10000,
    ngram_range=(1, 2)
)

# Convert text into numerical features
X = vectorizer.fit_transform(df["clean_review"])

# Create directory if not available
os.makedirs("models", exist_ok=True)

# Save vectorizer
joblib.dump(vectorizer, "models/tfidf_vectorizer.pkl")

print("Missing values after cleaning:", df["clean_review"].isnull().sum())
print("TF-IDF Shape:", X.shape)
