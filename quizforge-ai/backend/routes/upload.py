"""
Upload route — document ingestion and text extraction.
Extracted text is stored in memory so the quiz route can use it.
"""

import os
import uuid
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename

from utils.parser import extract_text
from utils.ocr import ocr_extract
from routes.quiz import store_text

upload_bp = Blueprint("upload", __name__)

UPLOAD_FOLDER    = "/tmp/quizforge_uploads"
ALLOWED_EXT      = {"pdf", "docx", "txt", "png", "jpg", "jpeg"}
MAX_FILE_BYTES   = 10 * 1024 * 1024  # 10 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def _allowed(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


@upload_bp.route("/upload", methods=["POST"])
def upload_document():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "Empty filename"}), 400
    if not _allowed(file.filename):
        return jsonify({"error": "Unsupported file type"}), 415

    doc_id   = str(uuid.uuid4())
    filename = secure_filename(file.filename)
    ext      = filename.rsplit(".", 1)[1].lower()
    path     = os.path.join(UPLOAD_FOLDER, f"{doc_id}.{ext}")
    file.save(path)

    # Choose extraction strategy
    if ext in {"png", "jpg", "jpeg"}:
        text = ocr_extract(path, mode="image")
    elif ext == "pdf":
        text = extract_text(path, filetype="pdf")
        if len(text.strip()) < 80:          # Likely scanned — fall back to OCR
            text = ocr_extract(path, mode="pdf")
    elif ext == "docx":
        text = extract_text(path, filetype="docx")
    else:
        text = extract_text(path, filetype="txt")

    if not text.strip():
        return jsonify({"error": "Could not extract any text from the document"}), 422

    # Cache text for the quiz route
    store_text(doc_id, text)

    return jsonify({
        "doc_id":     doc_id,
        "filename":   filename,
        "char_count": len(text),
        "preview":    text[:500],
    }), 200
