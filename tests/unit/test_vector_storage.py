
from app.ingestion.loaders import load_document
from app.ingestion.chunking import chunk_documents
from app.retrieval.embeddings import embedding_service

from app.db.session import SessionLocal
from app.db.models import Document, DocumentChunk


file_path = "data/sample-docs/Company_Policy.pdf"

# Step 1: Load document
documents = load_document(file_path)

# Step 2: Create chunks
chunks = chunk_documents(documents)

# Step 3: Generate embeddings
texts = [chunk["content"] for chunk in chunks]
embeddings = embedding_service.generate_embeddings(texts)

# Step 4: Store in PostgreSQL
db = SessionLocal()

try:
    filename = documents[0]["source"]

    existing = (
        db.query(Document)
        .filter(Document.filename == filename)
        .first()
    )

    if existing:
        db.delete(existing)
        db.flush()

    document = Document(filename=filename)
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

    print("Document stored successfully!")
    print("Document ID:", document.id)
    print("Total chunks stored:", len(chunks))
    print("Embedding dimensions:", len(embeddings[0]))

except Exception:
    db.rollback()
    raise

finally:
    db.close()
