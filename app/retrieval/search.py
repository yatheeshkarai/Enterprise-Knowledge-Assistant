
from sqlalchemy import text

from app.db.session import SessionLocal
from app.retrieval.embeddings import embedding_service


def semantic_search(query: str, top_k: int = 3):

    # 1. Generate embedding for user query
    query_embedding = embedding_service.generate_embedding(query)

    # 2. Connect to PostgreSQL
    db = SessionLocal()

    try:
        # 3. Search for similar chunks using cosine distance
        sql = text("""
            SELECT
                dc.id,
                dc.document_id,
                dc.content,
                dc.page_number,
                dc.chunk_index,
                d.filename,
                dc.embedding <=> CAST(:query_embedding AS vector) AS distance
            FROM document_chunks dc
            JOIN documents d ON dc.document_id = d.id
            ORDER BY dc.embedding <=> CAST(:query_embedding AS vector)
            LIMIT :top_k
        """)

        result = db.execute(
            sql,
            {
                "query_embedding": str(query_embedding),
                "top_k": top_k
            }
        )

        return [dict(row._mapping) for row in result]

    finally:
        db.close()
