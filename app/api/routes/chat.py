
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.rag.pipeline import ask_question


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


# Temporary in-memory conversation storage
conversation_history = {}


class ChatRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        max_length=1000
    )

    session_id: str = Field(
        ...,
        min_length=1,
        max_length=100
    )


class ChatResponse(BaseModel):
    question: str
    answer: str
    sources: list[dict]


@router.post("/ask", response_model=ChatResponse)
def chat(request: ChatRequest):

    try:
        # Get previous conversation
        history = conversation_history.get(
            request.session_id, []
        )

        # Generate answer using RAG pipeline
        result = ask_question(
            question=request.question,
            chat_history=history
        )

        # Save current conversation
        history.append({
            "question": request.question,
            "answer": result["answer"]
        })

        conversation_history[request.session_id] = history

        return result

    except Exception as e:
        print("Chat error:", str(e))

        raise HTTPException(
            status_code=500,
            detail="Failed to generate answer. Please try again."
        )
