import json
from functools import lru_cache
from pathlib import Path

from fastapi import FastAPI, Query

from .ingestion import DocumentChunk
from .retrieval import TfidfRetriever
from .retrieval import HybridRerankingRetriever


CHUNKS_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "processed_chunks.json"
)

app = FastAPI(title="Sri Lanka Gems & Jewellery Copilot")


@lru_cache(maxsize=1)
def load_chunks() -> list[DocumentChunk]:
    if not CHUNKS_FILE.exists():
        raise RuntimeError(
            "Processed chunks were not found. "
            "Run backend/ingest_sources.py first."
        )

    raw_chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    return [DocumentChunk(**chunk) for chunk in raw_chunks]


@lru_cache(maxsize=1)
def get_retriever() -> HybridRerankingRetriever:
    return HybridRerankingRetriever(load_chunks())


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/documents/chunks")
def get_document_chunks():
    chunks = load_chunks()
    document_ids = {chunk.document_id for chunk in chunks}

    return {
        "document_count": len(document_ids),
        "chunk_count": len(chunks),
        "chunks": [
            {
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "title": chunk.title,
                "source_path": chunk.source_path,
                "source_url": chunk.source_url,
                "source_type": chunk.source_type,
                "page_number": chunk.page_number,
                "fetched_at": chunk.fetched_at,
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
    results = get_retriever().search(query, top_k=top_k)

    return {
        "query": query,
        "results": [
            {
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "title": chunk.title,
                "source_path": chunk.source_path,
                "source_url": chunk.source_url,
                "source_type": chunk.source_type,
                "page_number": chunk.page_number,
                "fetched_at": chunk.fetched_at,
                "score": round(score, 4),
                "text": chunk.text,
            }
            for chunk, score in results
        ],
    }