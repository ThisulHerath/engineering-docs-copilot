from pathlib import Path

from fastapi import FastAPI, Query

from .ingestion import chunk_documents, load_markdown_documents
from .retrieval import TfidfRetriever

app = FastAPI(title="Engineering Docs Copilot")

DOCUMENTS_DIRECTORY = (
    Path(__file__).resolve().parent.parent / "data" / "documents"
)


def load_chunks():
    documents = load_markdown_documents(DOCUMENTS_DIRECTORY)
    return chunk_documents(documents)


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


@app.get("/search")
def search_documents(
    query: str = Query(min_length=1),
    top_k: int = Query(default=3, ge=1, le=10),
):
    chunks = load_chunks()
    retriever = TfidfRetriever(chunks)
    results = retriever.search(query, top_k=top_k)

    return {
        "query": query,
        "results": [
            {
                "chunk_id": chunk.chunk_id,
                "title": chunk.title,
                "source_path": chunk.source_path,
                "score": round(score, 4),
                "text": chunk.text,
            }
            for chunk, score in results
        ],
    }