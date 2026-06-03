"""
OCR Utility — Text extraction from images and scanned PDFs.

Supports:
- Tesseract (pytesseract) for general OCR
- EasyOCR for multilingual and handwritten text
"""

import os
from typing import Literal


def ocr_extract(
    file_path: str,
    mode: Literal['image', 'pdf'] = 'image',
    engine: Literal['tesseract', 'easyocr', 'auto'] = 'auto',
    lang: str = 'eng',
) -> str:
    """
    Extract text from an image or scanned PDF using OCR.

    Args:
        file_path: Path to the image or PDF file.
        mode: 'image' for direct images, 'pdf' for scanned PDFs.
        engine: OCR engine to use. 'auto' picks the best for the language.
        lang: Tesseract language code (e.g. 'eng', 'hin', 'tel').

    Returns:
        Extracted text as a string.
    """
    if engine == 'auto':
        # Use EasyOCR for non-English; Tesseract for English
        engine = 'tesseract' if lang == 'eng' else 'easyocr'

    if engine == 'tesseract':
        return _tesseract_extract(file_path, mode=mode, lang=lang)
    else:
        return _easyocr_extract(file_path, mode=mode)


def _tesseract_extract(file_path: str, mode: str, lang: str) -> str:
    """Extract text using Tesseract via pytesseract."""
    try:
        import pytesseract
        from PIL import Image

        if mode == 'image':
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image, lang=lang)
            image.close()
            return text

        elif mode == 'pdf':
            import fitz  # PyMuPDF
            doc = fitz.open(file_path)
            temp_files = []
            full_text = []
            try:
                for page in doc:
                    pix = page.get_pixmap(dpi=300)
                    img_path = f'{file_path}_page_{page.number}.png'
                    pix.save(img_path)
                    temp_files.append(img_path)
                    image = Image.open(img_path)
                    full_text.append(pytesseract.image_to_string(image, lang=lang))
                    image.close()
            finally:
                doc.close()
                # Clean up temporary page images
                for tmp in temp_files:
                    try:
                        os.remove(tmp)
                    except OSError:
                        pass
            return '\n\n'.join(full_text)

        return ''

    except ImportError as e:
        raise RuntimeError(
            f'Tesseract dependency missing: {e}. '
            'Install with: pip install pytesseract pillow'
        )


def _easyocr_extract(file_path: str, mode: str) -> str:
    """Extract text using EasyOCR (supports 80+ languages including Indian scripts)."""
    try:
        import easyocr

        # EasyOCR language list — add more as needed
        reader = easyocr.Reader(['en', 'hi'], gpu=False)

        if mode == 'image':
            results = reader.readtext(file_path, detail=0)
            return ' '.join(results)

        elif mode == 'pdf':
            import fitz
            doc = fitz.open(file_path)
            full_text = []
            try:
                for page in doc:
                    pix = page.get_pixmap(dpi=300)
                    img_bytes = pix.tobytes('png')
                    results = reader.readtext(img_bytes, detail=0)
                    full_text.append(' '.join(results))
            finally:
                doc.close()
            return '\n\n'.join(full_text)

        return ''

    except ImportError as e:
        raise RuntimeError(
            f'EasyOCR dependency missing: {e}. '
            'Install with: pip install easyocr'
        )
