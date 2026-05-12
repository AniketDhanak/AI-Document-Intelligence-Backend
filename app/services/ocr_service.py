import pytesseract
from PIL import Image
import io
from pdf2image import convert_from_bytes

def extract_text_from_file(filename: str, file_bytes: bytes):
    if filename.lower().endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    else:
        return extract_text_from_image(file_bytes)


def extract_text_from_image(file_bytes: bytes):
    image = Image.open(io.BytesIO(file_bytes)).convert("L")  # grayscale
    return pytesseract.image_to_string(image, config="--psm 6")

def extract_text_from_pdf(file_bytes: bytes):
    images = convert_from_bytes(file_bytes)
    full_text = ""

    for img in images:
        text = pytesseract.image_to_string(img, config="--psm 6")
        full_text += text + "\n"

    return full_text