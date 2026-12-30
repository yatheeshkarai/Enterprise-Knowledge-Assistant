
import requests

BASE_URL = "http://127.0.0.1:8000"

def upload_document(file):
    response = requests.post(
        f"{BASE_URL}/documents/upload",
        files={
            "file": (
                file.name,
                file.getvalue(),
                file.type
            )
        },
        timeout=120
    )

    response.raise_for_status()
    return response.json()

def get_documents():
    response = requests.get(
        f"{BASE_URL}/documents/",
        timeout=30
    )

    response.raise_for_status()
    return response.json()

def delete_document(document_id):
    response = requests.delete(
        f"{BASE_URL}/documents/{document_id}",
        timeout=30
    )

    response.raise_for_status()
    return response.json()

def ask_question(question):
    response = requests.post(
        f"{BASE_URL}/chat/ask",
        json={"question": question},
        timeout=120
    )

    response.raise_for_status()
    return response.json()