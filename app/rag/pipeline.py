
from app.retrieval.search import semantic_search
from app.rag.generation import generation_service
from app.rag.query_rewriter import query_rewriter


def ask_question(
    question: str,
    chat_history: list = None
):

    if chat_history is None:
        chat_history = []

    # Step 1: Rewrite the question using conversation history
    search_query = query_rewriter.rewrite_query(
        question=question,
        chat_history=chat_history
    )

    print("Original question:", question)
    print("Rewritten search query:", search_query)

    # Step 2: Retrieve relevant document chunks
    results = semantic_search(
        query=search_query,
        top_k=3
    )

    if not results:
        return {
            "question": question,
            "answer": "No relevant information found in the documents.",
            "sources": []
        }

    # Step 3: Prepare context
    context_parts = []

    for result in results:
        context_parts.append(
            f"""
Source: {result['filename']}
Page: {result['page_number']}
Content: {result['content']}
"""
        )

    context = "\n".join(context_parts)

    # Step 4: Generate answer using Gemini
    answer = generation_service.generate_answer(
        question=question,
        context=context,
        chat_history=chat_history
    )

    # Step 5: Prepare citations
    sources = [
        {
            "filename": result["filename"],
            "page_number": result["page_number"],
            "distance": round(float(result["distance"]), 4)
        }
        for result in results
    ]

    return {
        "question": question,
        "answer": answer,
        "sources": sources
    }
