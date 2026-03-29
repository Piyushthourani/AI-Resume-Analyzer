"""
tools/resume_parser.py
Extracts plain text from PDF or DOCX resume files.
Accepts raw bytes (from Streamlit file uploader) — no disk writes needed.
"""

import io
import fitz        # PyMuPDF
import docx        # python-docx


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF given its raw bytes."""
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text.strip()


def extract_text_from_docx(file_bytes: bytes) -> str:
    """Extract text from a DOCX given its raw bytes."""
    doc = docx.Document(io.BytesIO(file_bytes))
    paragraphs = [para.text for para in doc.paragraphs if para.text.strip()]
    return "\n".join(paragraphs).strip()


def extract_text(file_bytes: bytes, filename: str) -> str:
    """
    Detect file type from filename extension and extract text.

    Args:
        file_bytes: Raw bytes of the uploaded file.
        filename:   Original filename (used to detect .pdf or .docx).

    Returns:
        Extracted plain text, or an error message for unsupported formats.
    """
    name_lower = filename.lower()
    if name_lower.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    elif name_lower.endswith(".docx"):
        return extract_text_from_docx(file_bytes)
    else:
        return "Unsupported file format. Please upload a PDF or DOCX file."
