from fastapi import FastAPI, HTTPException
from sqlalchemy import text

from app.core.config import settings
from app.db.session import engine
from app.api.routes.chat import router as chat_router
from app.api.routes.documents import router as documents_router


app = FastAPI(
    title=settings.app_name,
    description="Production-grade RAG application",
    version="1.0.0"
)

app.include_router(chat_router)
app.include_router(documents_router)

@app.get("/")
def root():

    return {
        "message": "Enterprise Knowledge Assistant API",
        "status": "running"
    }


@app.get("/health")
def health():

    try:

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected"
        }

    except Exception as e:

        raise HTTPException(
            status_code=503,
            detail={
                "status": "unhealthy",
                "database": "disconnected"
            }
        )
