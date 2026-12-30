
from app.retrieval.search import semantic_search

query = "What is the company's password security policy?"

results = semantic_search(query, top_k=3)

print("\nSearch Query:", query)
print("\nTop Matching Results:")

for index, result in enumerate(results, start=1):
    print(f"\nResult {index}")
    print("File:", result["filename"])
    print("Page:", result["page_number"])
    print("Distance:", result["distance"])
    print("Content:", result["content"])
