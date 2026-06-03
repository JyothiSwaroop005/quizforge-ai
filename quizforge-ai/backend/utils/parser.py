"""
Document Parser — Extracts text from PDF, DOCX, and TXT files.
"""

from typing import Literal


def extract_text(
    file_path: str,
    filetype: Literal['pdf', 'docx', 'txt'],
) -> str:
    """
    Extract plain text from a document.

    Args:
        file_path: Path to the document.
        filetype: Type of document ('pdf', 'docx', 'txt').

    Returns:
        Extracted text as a string.
    """
    extractors = {
        'pdf':  _extract_pdf,
        'docx': _extract_docx,
        'txt':  _extract_txt,
    }
    extractor = extractors.get(filetype)
    if not extractor:
        raise ValueError(f'Unsupported filetype: {filetype}')
    return extractor(file_path)


def _extract_pdf(file_path: str) -> str:
    """Extract text from a native (non-scanned) PDF using pdfplumber."""
    try:
        import pdfplumber
        full_text = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    full_text.append(text)
        return '\n\n'.join(full_text)
    except ImportError:
        # Fallback to PyMuPDF
        return _extract_pdf_fitz(file_path)


def _extract_pdf_fitz(file_path: str) -> str:
    """Extract text from PDF using PyMuPDF (fitz)."""
    try:
        import fitz
        doc = fitz.open(file_path)
        try:
            return '\n\n'.join(page.get_text() for page in doc)
        finally:
            doc.close()
    except ImportError as e:
        raise RuntimeError(
            f'No PDF extraction library found: {e}. '
            'Install with: pip install pdfplumber PyMuPDF'
        )


def _extract_docx(file_path: str) -> str:
    """Extract text from a DOCX file."""
    try:
        from docx import Document
        doc = Document(file_path)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        return '\n\n'.join(paragraphs)
    except ImportError as e:
        raise RuntimeError(
            f'python-docx not installed: {e}. '
            'Install with: pip install python-docx'
        )


def _extract_txt(file_path: str) -> str:
    """Read plain text file."""
    with open(file_path, 'r', encoding='utf-8', errors='replace') as f:
        return f.read()
