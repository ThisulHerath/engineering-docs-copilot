from pathlib import Path

from fastapi import FastAPI

from .ingestion import chunk_documents, load_markdown_documents

app = FastAPI(title="Engineering Docs Copilot")

DOCUMENTS_DIRECTORY = (
    Path(__file__).resolve().parent.parent / "data" / "documents"
)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/documents/chunks")
def get_document_chunks():
    documents = load_markdown_documents(DOCUMENTS_DIRECTORY)
    chunks = chunk_documents(documents)

    return {
        "document_count": len(documents),
        "chunk_count": len(chunks),
        "chunks": [
            {
                "chunk_id": chunk.chunk_id,
                "title": chunk.title,
                "source_path": chunk.source_path,
                "chunk_index": chunk.chunk_index,
                "start_char": chunk.start_char,
                "end_char": chunk.end_char,
                "text": chunk.text,
            }
            for chunk in chunks
        ],
    }