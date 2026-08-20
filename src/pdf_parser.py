"""
PDF Parser Module
In-memory PDF text extraction, validation, section detection, and metadata parsing.
"""

import io
import re
import logging
from typing import Dict, Any, Tuple, Optional, Union

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Standard resume section regex patterns
SECTION_PATTERNS = {
    "Summary": r"(?:summary|professional\s+summary|profile|about\s+me|objective|career\s+objective)",
    "Experience": r"(?:experience|work\s+experience|professional\s+experience|employment\s+history|career\s+history)",
    "Education": r"(?:education|academic\s+background|qualifications|academic\s+history)",
    "Skills": r"(?:skills|technical\s+skills|core\s+competencies|key\s+skills|expertise|technologies)",
    "Projects": r"(?:projects|personal\s+projects|academic\s+projects|key\s+projects|portfolio)",
    "Certifications": r"(?:certifications|certificates|licenses|accreditations|courses)",
    "Awards": r"(?:awards|honors|achievements|publications|recognitions)"
}


def extract_text_from_pdf(file_input: Union[io.BytesIO, bytes, str, Any]) -> Tuple[str, Dict[str, Any], Optional[str]]:
    """
    Extract raw text and metadata from a PDF file in-memory.

    Args:
        file_input: In-memory bytes, BytesIO, Streamlit UploadedFile, or file path.

    Returns:
        Tuple of (extracted_text, metadata_dict, error_message).
    """
    import pypdf

    # Handle input type conversion to BytesIO stream
    stream: io.BytesIO
    filename = "resume.pdf"

    if hasattr(file_input, "name"):
        filename = file_input.name

    if isinstance(file_input, bytes):
        stream = io.BytesIO(file_input)
    elif isinstance(file_input, io.BytesIO):
        stream = file_input
    elif hasattr(file_input, "read") and hasattr(file_input, "seek"):
        file_bytes = file_input.read()
        if hasattr(file_input, "seek"):
            file_input.seek(0)
        stream = io.BytesIO(file_bytes)
    elif isinstance(file_input, str):
        try:
            with open(file_input, "rb") as f:
                stream = io.BytesIO(f.read())
        except Exception as e:
            return "", {}, f"Could not open file at '{file_input}': {str(e)}"
    else:
        return "", {}, "Unsupported file input format."

    # Validate PDF signature (magic bytes %PDF-)
    stream.seek(0)
    magic_bytes = stream.read(5)
    stream.seek(0)

    if not magic_bytes.startswith(b"%PDF"):
        return "", {}, "Invalid file format: Uploaded file is not a valid PDF document (missing %PDF header)."

    extracted_pages = []
    page_count = 0
    try:
        reader = pypdf.PdfReader(stream)

        if reader.is_encrypted:
            try:
                # Try decrypting with blank password
                reader.decrypt("")
            except Exception:
                return "", {}, "Encrypted PDF: The uploaded PDF is password-protected and cannot be read."

        page_count = len(reader.pages)
        if page_count == 0:
            return "", {}, "The uploaded PDF document contains 0 pages."

        for idx, page in enumerate(reader.pages):
            try:
                page_text = page.extract_text() or ""
                if page_text.strip():
                    extracted_pages.append(page_text.strip())
            except Exception as page_err:
                logger.warning(f"Error extracting text from page {idx + 1}: {page_err}")

    except pypdf.errors.PdfReadError as pdf_err:
        return "", {}, f"Corrupted PDF document: {str(pdf_err)}"
    except Exception as e:
        return "", {}, f"Failed to parse PDF: {str(e)}"

    full_text = "\n\n".join(extracted_pages).strip()

    # Check for empty extracted text (e.g. scanned image-only PDF)
    if not full_text:
        return "", {
            "page_count": page_count,
            "filename": filename,
            "is_scanned": True
        }, "No selectable text found in the PDF. The file may be a scanned image or contains protected vector outlines."

    # Clean null bytes or rogue non-printable control characters
    full_text = full_text.replace("\x00", " ")

    metadata = {
        "filename": filename,
        "page_count": page_count,
        "char_count": len(full_text),
        "word_count": len(full_text.split()),
        "is_scanned": False
    }

    return full_text, metadata, None


def detect_sections(text: str) -> Dict[str, str]:
    """
    Detect standard resume sections and extract their approximate content.

    Args:
        text: Raw resume text.

    Returns:
        Dict mapping section names to detected text snippets.
    """
    sections: Dict[str, str] = {}
    if not text:
        return sections

    lines = [line.strip() for line in text.split("\n") if line.strip()]
    if not lines:
        return sections

    current_section = "General"
    section_buffers: Dict[str, list] = {current_section: []}

    for line in lines:
        matched_section = None
        # Check if line looks like a header (short length, matches pattern)
        if len(line) < 45:
            for sec_name, pattern in SECTION_PATTERNS.items():
                if re.fullmatch(pattern, line, re.IGNORECASE) or re.match(rf"^{pattern}\s*[:\-_]?$", line, re.IGNORECASE):
                    matched_section = sec_name
                    break

        if matched_section:
            current_section = matched_section
            if current_section not in section_buffers:
                section_buffers[current_section] = []
        else:
            section_buffers[current_section].append(line)

    for sec_name, sec_lines in section_buffers.items():
        content = " ".join(sec_lines).strip()
        if content:
            sections[sec_name] = content

    return sections


def parse_resume(file_input: Union[io.BytesIO, bytes, str, Any]) -> Dict[str, Any]:
    """
    High-level resume parser function returning structured resume analysis dictionary.

    Args:
        file_input: PDF file stream or bytes.

    Returns:
        Dictionary containing extracted text, metadata, detected sections, and error status.
    """
    text, meta, error = extract_text_from_pdf(file_input)

    if error:
        return {
            "success": False,
            "error": error,
            "raw_text": "",
            "metadata": meta,
            "sections": {}
        }

    sections = detect_sections(text)

    return {
        "success": True,
        "error": None,
        "raw_text": text,
        "metadata": meta,
        "sections": sections
    }
