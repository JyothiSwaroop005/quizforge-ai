# QuizForge AI 🧠

> AI-powered quiz generation from documents — aligned with Bloom's Taxonomy.

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=flat&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Patent](https://img.shields.io/badge/Patent-Provisional%20Filed-orange)](docs/patent-note.md)

---

## Overview

QuizForge AI is an automated quiz generation platform that transforms uploaded documents (PDFs, images, text files) into structured quizzes using OCR, LLM-powered NLP, and Bloom's Taxonomy cognitive levels.

Built as part of a provisional patent filing with the **Indian Patent Office**.

---

## Features

- 📄 **Document Parsing** — PDF, DOCX, TXT, and image uploads
- 🔍 **OCR Integration** — Extract text from scanned documents and images (Tesseract + EasyOCR)
- 🧪 **Bloom's Taxonomy Alignment** — Questions mapped to Remember, Understand, Apply, Analyze, Evaluate, Create
- 🌐 **Multilingual Support** — Question generation for 22+ languages via LLM prompting
- 🤖 **LLM Question Generation** — Context-aware MCQ, True/False, and short-answer generation via Groq (LLaMA 3.1)
- ✅ **Instant Scoring** — Submit answers and get instant results with correct answer highlights
- ⚡ **Web Interface** — Clean, responsive UI for document upload and quiz interaction

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | HTML5, CSS3, JavaScript (Vanilla) |
| Backend | Python 3.10+, Flask |
| LLM | Groq API (LLaMA 3.1 8B Instant) |
| OCR | Tesseract OCR, EasyOCR |
| Document Parsing | PyMuPDF, pdfplumber, python-docx |

---

## Project Structure

```
quizforge-ai/
├── frontend/               # HTML/CSS/JS UI
│   ├── index.html
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── app.js
├── backend/                # Flask API
│   ├── app.py
│   ├── routes/
│   │   ├── upload.py
│   │   └── quiz.py
│   ├── utils/
│   │   ├── ocr.py
│   │   ├── parser.py
│   │   └── nlp_generator.py
│   └── models/
│       └── bloom_taxonomy.py
├── docs/
│   └── patent-note.md
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Getting Started

### Prerequisites

```bash
python >= 3.10
tesseract-ocr (system package)
```

### Installation

```bash
# Clone the repository
git clone https://github.com/SannidhiSriram-06/quizforge-ai.git
cd quizforge-ai

# Install Python dependencies
pip install -r requirements.txt

# Install Tesseract (macOS)
brew install tesseract

# Install Tesseract (Ubuntu/Debian)
# sudo apt-get install tesseract-ocr
# sudo apt-get install tesseract-ocr-hin tesseract-ocr-tel  # Indian language packs

# Add your Groq API key
cp .env.example .env
# Edit .env and add your key from https://console.groq.com/keys

# Run the backend
cd backend
python app.py
```

Then open `frontend/index.html` in your browser, or serve it:

```bash
cd frontend
python -m http.server 3000
```

The frontend connects to the Flask backend at `http://localhost:5000`.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/upload` | Upload a document and extract text |
| POST | `/api/generate` | Generate quiz from uploaded document |
| GET | `/api/quiz/:id` | Retrieve generated quiz |
| POST | `/api/submit` | Submit quiz answers and get score |
| GET | `/api/health` | Health check |

---

## Patent

This project was submitted as part of a **Provisional Patent Application** filed with the **Indian Patent Office (IPO)** covering the novel multilingual NLP-based question generation pipeline aligned with Bloom's Taxonomy.

See [`docs/patent-note.md`](docs/patent-note.md) for details.

---

## Contributors

- **Sannidhi Sriram** — Architecture, NLP pipeline, OCR integration, UI

---

## License

MIT License. See [LICENSE](LICENSE).
