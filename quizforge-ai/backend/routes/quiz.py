"""
Quiz route — generates questions via Groq API.
"""

import uuid
import datetime
from flask import Blueprint, request, jsonify
from utils.nlp_generator import generate_questions

quiz_bp = Blueprint("quiz", __name__)

# Simple in-memory store (use Redis/DB for production)
_quiz_store: dict = {}
_text_store: dict = {}  # doc_id -> extracted text, set by upload route


@quiz_bp.route("/generate", methods=["POST"])
def generate_quiz():
    """
    POST /api/generate
    Body: {
      doc_id, num_questions, bloom_level,
      question_types: ["mcq","tf","sa"], language
    }
    """
    body = request.get_json()
    if not body:
        return jsonify({"error": "Request body required"}), 400

    doc_id = body.get("doc_id")
    if not doc_id:
        return jsonify({"error": "doc_id is required"}), 400

    # Validate num_questions — guard against non-integer values
    try:
        num_questions = min(int(body.get("num_questions", 10)), 30)
        if num_questions < 1:
            num_questions = 1
    except (ValueError, TypeError):
        return jsonify({"error": "num_questions must be a valid integer"}), 400

    bloom_level    = body.get("bloom_level", "all")
    question_types = body.get("question_types", ["mcq", "tf"])
    language       = body.get("language", "en")

    # Validate bloom_level
    valid_blooms = {"all", "remember", "understand", "apply", "analyze", "evaluate", "create"}
    if bloom_level not in valid_blooms:
        return jsonify({"error": f"Invalid bloom_level. Must be one of: {', '.join(sorted(valid_blooms))}"}), 400

    # Validate question_types
    valid_types = {"mcq", "tf", "sa"}
    if not isinstance(question_types, list) or not all(t in valid_types for t in question_types):
        return jsonify({"error": f"question_types must be a list containing: {', '.join(sorted(valid_types))}"}), 400

    # Validate language
    if not isinstance(language, str) or len(language) < 2:
        return jsonify({"error": "language must be a valid ISO code (e.g. 'en', 'hi')"}), 400

    text = _text_store.get(doc_id)
    if not text:
        return jsonify({"error": "Document not found. Upload it first via /api/upload"}), 404

    try:
        questions = generate_questions(
            text=text,
            num=num_questions,
            types=question_types,
            language=language,
            bloom_level=bloom_level,
        )
    except Exception as e:
        return jsonify({"error": f"Question generation failed: {str(e)}"}), 500

    quiz_id = str(uuid.uuid4())
    quiz = {
        "quiz_id":        quiz_id,
        "doc_id":         doc_id,
        "language":       language,
        "bloom_level":    bloom_level,
        "question_count": len(questions),
        "questions":      questions,
        "created_at":     datetime.datetime.utcnow().isoformat(),
    }
    _quiz_store[quiz_id] = quiz
    return jsonify(quiz), 201


@quiz_bp.route("/quiz/<quiz_id>", methods=["GET"])
def get_quiz(quiz_id: str):
    quiz = _quiz_store.get(quiz_id)
    if not quiz:
        return jsonify({"error": "Quiz not found"}), 404
    return jsonify(quiz), 200


@quiz_bp.route("/submit", methods=["POST"])
def submit_quiz():
    """
    POST /api/submit
    Body: { quiz_id, answers: { "1": 2, "2": true, "3": "user text" } }
    """
    body = request.get_json()
    if not body:
        return jsonify({"error": "Request body required"}), 400

    quiz_id = body.get("quiz_id")
    if not quiz_id:
        return jsonify({"error": "quiz_id is required"}), 400

    answers = body.get("answers", {})

    quiz = _quiz_store.get(quiz_id)
    if not quiz:
        return jsonify({"error": "Quiz not found"}), 404

    results = []
    correct = 0
    total   = 0

    for q in quiz["questions"]:
        if q["type"] == "sa":
            continue
        total += 1
        user_ans   = answers.get(str(q["id"]))
        correct_ans = q["answer"]

        # Normalise TF answers (frontend may send "true"/"false" strings)
        if q["type"] == "tf":
            if isinstance(user_ans, str):
                user_ans = user_ans.lower() == "true"
            is_correct = user_ans == correct_ans
        else:
            is_correct = str(user_ans) == str(correct_ans)

        if is_correct:
            correct += 1

        results.append({
            "question_id":    q["id"],
            "correct":        is_correct,
            "user_answer":    user_ans,
            "correct_answer": correct_ans,
        })

    pct = round((correct / total) * 100, 1) if total > 0 else 0
    return jsonify({
        "quiz_id":    quiz_id,
        "score":      f"{correct}/{total}",
        "percentage": pct,
        "results":    results,
    }), 200


# Exposed so upload route can populate it
def store_text(doc_id: str, text: str):
    _text_store[doc_id] = text
