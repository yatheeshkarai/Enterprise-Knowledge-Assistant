
from app.rag.pipeline import ask_question

question = "What are the company's password security rules?"

response = ask_question(question)

print("\nQUESTION:")
print(response["question"])

print("\nAI GENERATED ANSWER:")
print(response["answer"])

print("\nSOURCES:")
for source in response["sources"]:
    print(source)