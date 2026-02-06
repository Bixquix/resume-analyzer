import os
import pdfplumber
import docx

def extract_text_from_file(file_path: str) -> str:
    """Extract text from PDF or DOCX file"""
    ext = os.path.splitext(file_path)[1].lower()
    text = ""

    if ext == ".pdf":
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    text += page.extract_text() or ""
        except Exception as e:
            return f"Error reading PDF: {e}"

    elif ext == ".docx":
        try:
            doc = docx.Document(file_path)
            for para in doc.paragraphs:
                text += para.text + "\n"
        except Exception as e:
            return f"Error reading DOCX: {e}"

    else:
        return "Unsupported file format"

    return text.strip()
