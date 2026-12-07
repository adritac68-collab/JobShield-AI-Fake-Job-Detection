
from flask import Flask, render_template, request
import joblib
import sqlite3
import json
import os

from datetime import datetime
from utils.analyzer import detect_patterns

app = Flask(__name__)

# Load trained model
model = joblib.load("model/fake_job_model.pkl")
vectorizer = joblib.load("model/tfidf_vectorizer.pkl")

# Create database
os.makedirs("database", exist_ok=True)

def init_db():
    con = sqlite3.connect("database/history.db")
    con.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT,
            title TEXT,
            company TEXT,
            prediction TEXT,
            risk_score REAL,
            flags TEXT
        )
    """)
    con.commit()
    con.close()

init_db()


def save_history(title, company, prediction, score, flags):
    con = sqlite3.connect("database/history.db")

    con.execute("""
        INSERT INTO history
        (created_at, title, company, prediction, risk_score, flags)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().strftime("%Y-%m-%d %H:%M"),
        title, company, prediction, score,
        json.dumps(flags)
    ))

    con.commit()
    con.close()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    title = request.form.get("title", "").strip()
    company = request.form.get("company", "").strip()
    website = request.form.get("website", "").strip()
    description = request.form.get("description", "").strip()
    requirements = request.form.get("requirements", "").strip()
    benefits = request.form.get("benefits", "").strip()
    location = request.form.get("location", "").strip()
    employment_type = request.form.get("employment_type", "")

    if not description:
        return "Please enter a job description.", 400

    # Prepare text for ML model
    text = " ".join([
        title, company, website, description,
        requirements, benefits, location,
        employment_type
    ])

    # ML prediction
    features = vectorizer.transform([text])

    prediction_value = model.predict(features)[0]

    fraud_index = list(model.classes_).index(1)
    score = model.predict_proba(features)[0][fraud_index] * 100

    if prediction_value == 1:
        result = "Potentially Fraudulent"
    else:
        result = "Likely Legitimate"

    # Find suspicious patterns
    flags = detect_patterns(text)

    # Save result
    save_history(title, company, result, score, flags)

    return render_template(
        "result.html",
        title=title,
        company=company,
        result=result,
        score=round(score, 2),
        flags=flags
    )


@app.route("/history")
def history():

    con = sqlite3.connect("database/history.db")
    con.row_factory = sqlite3.Row

    records = con.execute(
        "SELECT * FROM history ORDER BY id DESC"
    ).fetchall()

    con.close()

    return render_template("history.html", records=records)


if __name__ == "__main__":
    app.run(debug=True)
