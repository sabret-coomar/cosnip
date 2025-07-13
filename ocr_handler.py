import pytesseract
from PIL import Image
import sys
import os

class OCRHandler:
    def __init__(self, tesseract_cmd=None):
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        else:
            # Attempt to find tesseract on Windows default paths if not set
            if sys.platform == 'win32':
                default_path = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
                if os.path.exists(default_path):
                    pytesseract.pytesseract.tesseract_cmd = default_path

    def extract_text(self, image: Image.Image) -> str:
        try:
            # Use specific config for code if possible, but default is usually okay
            # --psm 6 Assume a single uniform block of text.
            text = pytesseract.image_to_string(image, config='--psm 6')
            return text
        except pytesseract.TesseractNotFoundError:
            return "Error: Tesseract is not installed or not found. Please install Tesseract-OCR and add it to your PATH."
        except Exception as e:
            return f"Error during OCR: {str(e)}"
