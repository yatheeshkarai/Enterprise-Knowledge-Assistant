
from pathlib import Path
from pypdf import PdfReader
from docx import Document


def load_pdf(file_path: str):

    reader = PdfReader(file_path)
    documents = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        if text.strip():
            documents.append({
                "content": text.strip(),
                "page_number": page_number,
                "source": Path(file_path).name
            })

    return documents


def load_docx(file_path: str):

    document = Document(file_path)

    text = "\n".join(
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    )

    if not text.strip():
        return []

    return [{
        "content": text.strip(),
        "page_number": None,
        "source": Path(file_path).name
    }]


def load_document(file_path: str):

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    extension = path.suffix.lower()

    if extension == ".pdf":
        return load_pdf(file_path)

    elif extension == ".docx":
        return load_docx(file_path)

    else:
        raise ValueError(
            "Only PDF and DOCX files are supported."
        )
