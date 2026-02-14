import pdfplumber
import pytesseract
from PIL import Image
import os
import io

# Set Tesseract path explicitly since it's not in PATH for the user
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def extract_text(filepath):
    """
    Extracts text from a file (PDF or Image).
    Prioritizes pdfplumber for PDFs, falls back to OCR if little text is found.
    """
    ext = os.path.splitext(filepath)[1].lower()
    
    if ext == '.pdf':
        return _extract_from_pdf(filepath)
    elif ext in ['.png', '.jpg', '.jpeg']:
        return _extract_from_image(filepath)
    else:
        return "Unsupported file format."

def _extract_from_pdf(filepath):
    text = ""
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        
        # If very little text extracted, might be a scanned PDF
        if len(text.strip()) < 50:
            return _ocr_pdf(filepath)
            
        return text
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

def _ocr_pdf(filepath):
    """
    Convert PDF pages to images and OCR them.
    Note: Requires pdf2image and poppler installed.
    If pdf2image fails (likely on windows without poppler setup), 
    we might need a fallback.
    """
    try:
        from pdf2image import convert_from_path
        images = convert_from_path(filepath)
        text = ""
        for image in images:
            text += pytesseract.image_to_string(image) + "\n"
        return text
    except ImportError:
        return "Error: pdf2image not installed or poppler not found. Cannot OCR scanned PDF."
    except Exception as e:
        return f"Error during OCR: {str(e)}"

def _extract_from_image(filepath):
    try:
        image = Image.open(filepath)
        return pytesseract.image_to_string(image)
    except Exception as e:
        return f"Error extracting from image: {str(e)}"
