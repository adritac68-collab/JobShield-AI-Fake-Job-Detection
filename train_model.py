
import pandas as pd
import joblib
import os

from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, accuracy_score

# Load dataset
data = pd.read_csv("dataset/fake_job_postings.csv")

# Select useful text columns
columns = [
    "title", "company_profile", "description",
    "requirements", "benefits", "location",
    "employment_type", "industry", "function"
]

# Handle missing columns and values
for col in columns:
    if col not in data.columns:
        data[col] = ""

data = data.dropna(subset=["fraudulent"])

# Combine text columns
X = data[columns].fillna("").astype(str).agg(" ".join, axis=1)
y = pd.to_numeric(data["fraudulent"])

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42,
    stratify=y
)

# Convert text into numerical features
vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=50000,
    ngram_range=(1, 2),
    min_df=2
)

X_train = vectorizer.fit_transform(X_train)
X_test = vectorizer.transform(X_test)

# Train model
model = LogisticRegression(
    max_iter=1000,
    class_weight="balanced"
)

model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)

print("Accuracy:", accuracy_score(y_test, predictions))
print(classification_report(y_test, predictions))

# Save model and vectorizer
os.makedirs("model", exist_ok=True)

joblib.dump(model, "model/fake_job_model.pkl")
joblib.dump(vectorizer, "model/tfidf_vectorizer.pkl")

print("Model trained and saved successfully!")
