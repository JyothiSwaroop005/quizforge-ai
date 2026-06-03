"""
QuizForge AI — Flask Backend
Run: python app.py
Requires: GROQ_API_KEY in environment (or .env file)
"""

import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables BEFORE any imports that need them
# Look for .env in the root directory (one level up from app.py)
env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
load_dotenv(dotenv_path=env_path)

# Validate critical config early
if not os.environ.get("GROQ_API_KEY") or os.environ.get("GROQ_API_KEY") == "your_groq_api_key_here":
    print("⚠️  WARNING: GROQ_API_KEY is not set. Quiz generation will fail.")
    print("   Get your key at: https://console.groq.com/keys")
    print("   Then add it to .env: GROQ_API_KEY=gsk_...")

from routes.upload import upload_bp
from routes.quiz import quiz_bp

app = Flask(__name__)
CORS(app)

app.register_blueprint(upload_bp, url_prefix="/api")
app.register_blueprint(quiz_bp,   url_prefix="/api")


@app.route("/api/health", methods=["GET"])
def health():
    return {"status": "ok", "service": "QuizForge AI"}, 200


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5001)
