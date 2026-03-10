"""
resume_parser.py
Member 1 - Resume Parser Engineer
Handles file upload validation and text extraction from PDF, DOCX, TXT files.
"""

import os
import pdfplumber
from docx import Document


ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}


def allowed_file(filename: str) -> bool:
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text_from_pdf(filepath: str) -> str:
    """Extract text from a PDF file using pdfplumber."""
    text = ""
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        raise ValueError(f"Failed to read PDF file: {str(e)}")
    return text.strip()


def extract_text_from_docx(filepath: str) -> str:
    """Extract text from a DOCX file using python-docx."""
    text = ""
    try:
        doc = Document(filepath)
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"
        # Also extract from tables inside the document
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text += cell.text + "\n"
    except Exception as e:
        raise ValueError(f"Failed to read DOCX file: {str(e)}")
    return text.strip()


def extract_text_from_txt(filepath: str) -> str:
    """Extract text from a plain TXT file."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read().strip()
    except Exception as e:
        raise ValueError(f"Failed to read TXT file: {str(e)}")


def parse_resume(filepath: str) -> str:
    """
    Main entry point for resume parsing.
    Detects file type and routes to the correct extractor.
    Returns raw extracted text.
    """
    ext = os.path.splitext(filepath)[1].lower()

    if ext == '.pdf':
        raw_text = extract_text_from_pdf(filepath)
    elif ext == '.docx':
        raw_text = extract_text_from_docx(filepath)
    elif ext == '.txt':
        raw_text = extract_text_from_txt(filepath)
    else:
        raise ValueError(f"Unsupported file format: {ext}")

    if not raw_text:
        raise ValueError("No text could be extracted from the uploaded file. The file may be empty or image-based.")

    return raw_text
