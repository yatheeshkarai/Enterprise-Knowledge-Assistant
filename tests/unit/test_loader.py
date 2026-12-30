from app.ingestion.loaders import load_document

file_path = "data/sample-docs/Company_Policy.pdf"

documents = load_document(file_path)

print("Total pages extracted:", len(documents))

for document in documents:
    print("\nPage:", document["page_number"])
    print("Source:", document["source"])
    print("Content:", document["content"][:300])