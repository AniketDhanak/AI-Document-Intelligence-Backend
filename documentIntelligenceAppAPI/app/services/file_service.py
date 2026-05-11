import os
from uuid import uuid4

UPLOAD_DIR = "uploads"


def save_uploaded_file(filename: str, content: bytes):

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    unique_filename = f"{uuid4()}_{filename}"

    file_path = os.path.join(
        UPLOAD_DIR,
        unique_filename
    )

    with open(file_path, "wb") as f:
        f.write(content)

    print("FILE SAVED AT:", os.path.abspath(file_path))

    return file_path