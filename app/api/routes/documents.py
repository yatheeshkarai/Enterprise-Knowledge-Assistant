
import os
import shutil
from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.ingestion.loaders import load_document
from app.ingestion.chunking import chunk_documents
from app.retrieval.embeddings import embedding_service

from app.db.session import SessionLocal
from app.db.models import Document, DocumentChunk


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

UPLOAD_DIR = "data/uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
def upload_document(file: UploadFile = File(...)):

    allowed_extensions = [".pdf", ".docx"]

    extension = os.path.splitext(file.filename)[1].lower()

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported."
        )

    # Generate a unique filename to avoid overwriting files
    stored_filename = f"{uuid4().hex}{extension}"
    file_path = os.path.join(UPLOAD_DIR, stored_filename)

    try:
        # Step 1: Save uploaded file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Step 2: Extract document text
        documents = load_document(file_path)

        if not documents or not any(
            doc["content"].strip() for doc in documents
        ):
            raise HTTPException(
                status_code=400,
                detail="No readable text found in document."
            )

        # Step 3: Create chunks
        chunks = chunk_documents(documents)

        if not chunks:
            raise HTTPException(
                status_code=400,
                detail="No text chunks could be generated."
            )

        # Step 4: Generate embeddings
        texts = [chunk["content"] for chunk in chunks]
        embeddings = embedding_service.generate_embeddings(texts)

        # Step 5: Store in PostgreSQL
        db = SessionLocal()

        try:
            document = Document(filename=stored_filename)
            db.add(document)
            db.flush()

            for chunk, embedding in zip(chunks, embeddings):
                db.add(
                    DocumentChunk(
                        document_id=document.id,
                        content=chunk["content"],
                        page_number=chunk["page_number"],
                        chunk_index=chunk["chunk_index"],
                        embedding=embedding
                    )
                )

            db.commit()

            return {
                "message": "Document uploaded and indexed successfully.",
                "document_id": document.id,
                "filename": file.filename,
                "total_chunks": len(chunks)
            }

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    except HTTPException:
        if os.path.exists(file_path):
            os.remove(file_path)
        raise

    except Exception:
        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(
            status_code=500,
            detail="Document processing failed."
        )

    finally:
        file.file.close()


from sqlalchemy.orm import Session
from app.db.models import Document


@router.get("/")
def list_documents():

    db = SessionLocal()

    try:
        documents = (
            db.query(Document)
            .order_by(Document.created_at.desc())
            .all()
        )

        return {
            "total_documents": len(documents),
            "documents": [
                {
                    "document_id": doc.id,
                    "filename": doc.filename,
                    "created_at": doc.created_at
                }
                for doc in documents
            ]
        }

    finally:
        db.close()



@router.get("/{document_id}")
def get_document(document_id: int):

    db = SessionLocal()

    try:
        document = (
            db.query(Document)
            .filter(Document.id == document_id)
            .first()
        )

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        return {
            "document_id": document.id,
            "filename": document.filename,
            "created_at": document.created_at,
            "total_chunks": len(document.chunks),
            "chunks": [
                {
                    "chunk_id": chunk.id,
                    "page_number": chunk.page_number,
                    "chunk_index": chunk.chunk_index,
                    "content": chunk.content
                }
                for chunk in document.chunks
            ]
        }

    finally:
        db.close()



@router.delete("/{document_id}")
def delete_document(document_id: int):

    db = SessionLocal()

    try:
        document = (
            db.query(Document)
            .filter(Document.id == document_id)
            .first()
        )

        if not document:
            raise HTTPException(
                status_code=404,
                detail="Document not found."
            )

        filename = document.filename

        # Delete database record and associated chunks
        db.delete(document)
        db.commit()

        # Delete uploaded file if it exists
        file_path = os.path.join(UPLOAD_DIR, filename)

        if os.path.exists(file_path):
            os.remove(file_path)

        return {
            "message": "Document deleted successfully.",
            "document_id": document_id,
            "filename": filename
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

