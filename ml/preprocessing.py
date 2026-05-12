import re

def clean_text(text: str) -> str:
    # normalize spaces
    text = re.sub(r"\s+", " ", text)

    # fix common OCR mistakes
    text = text.replace("Inv0ice", "Invoice")
    text = text.replace("T0tal", "Total")

    return text.strip()