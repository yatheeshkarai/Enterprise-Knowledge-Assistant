
from app.ingestion.loaders import load_document
from app.ingestion.chunking import chunk_documents

from app.retrieval.embeddings import embedding_service


file_path = "data/sample-docs/Company_Policy.pdf"

documents = load_document(file_path)

chunks = chunk_documents(documents)

texts = [
    chunk["content"]
    for chunk in chunks
]

embeddings = embedding_service.generate_embeddings(
    texts
)

print("Total chunks:", len(chunks))
print("Total embeddings:", len(embeddings))

for index, embedding in enumerate(embeddings):

    print("\nChunk:", index)
    print("Vector dimensions:", len(embedding))
    print("First 5 values:", embedding[:5])

