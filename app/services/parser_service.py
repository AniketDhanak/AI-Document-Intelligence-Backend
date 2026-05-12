import re
from ml.preprocessing import clean_text

def extract_invoice_data(text: str):
    text = clean_text(text)


    return {
    "invoice_number": extract_with_confidence(extract_invoice_number(text)),
    "total_amount": extract_with_confidence(extract_total(text)),
    "date": extract_with_confidence(extract_date(text)),
    "vendor": extract_with_confidence(extract_vendor(text))
}


# -------------------------------
# Invoice Number
# -------------------------------
def extract_invoice_number(text: str):
    patterns = [
        r"Invoice\s*(No|#|Number)[:\s]*([A-Z0-9-]+)",
        r"Bill\s*(No|#)[:\s]*([A-Z0-9-]+)"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(2)

    return None


# -------------------------------
# Total Amount
# -------------------------------
def extract_total(text: str):
    patterns = [
        r"Total\s*Amount[:\s₹]*([\d,]+\.\d{2})",
        r"Grand\s*Total[:\s₹]*([\d,]+\.\d{2})",
        r"Amount\s*Due[:\s₹]*([\d,]+\.\d{2})"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1)

    return None


# -------------------------------
# Date
# -------------------------------
def extract_date(text: str):
    patterns = [
        r"\b\d{2}/\d{2}/\d{4}\b",
        r"\b\d{2}-\d{2}-\d{4}\b",
        r"\b\d{4}-\d{2}-\d{2}\b"
    ]

    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(0)

    return None


# -------------------------------
# Vendor Name (basic heuristic)
# -------------------------------
def extract_vendor(text: str):
    lines = text.split(" ")

    # naive: first 5 words (works surprisingly well for many invoices)
    return " ".join(lines[:5])


def extract_with_confidence(value):
    return {
        "value": value,
        "confidence": 0.9 if value else 0.0
    }