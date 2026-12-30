
from app.ingestion.loaders import load_document
from app.ingestion.chunking import chunk_documents


file_path = "data/sample-docs/Company_Policy.pdf"

documents = load_document(file_path)

chunks = chunk_documents(documents)

print("Total pages:", len(documents))
print("Total chunks:", len(chunks))

for chunk in chunks:

    print("\nChunk index:", chunk["chunk_index"])
    print("Page:", chunk["page_number"])
    print("Source:", chunk["source"])
    print("Content:", chunk["content"])
