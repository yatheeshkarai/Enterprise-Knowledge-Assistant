
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings


def chunk_documents(documents):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    chunks = []

    for document in documents:

        text_chunks = text_splitter.split_text(
            document["content"]
        )

        for index, chunk_text in enumerate(text_chunks):

            chunks.append({
                "content": chunk_text,
                "source": document["source"],
                "page_number": document["page_number"],
                "chunk_index": index
            })

    return chunks
