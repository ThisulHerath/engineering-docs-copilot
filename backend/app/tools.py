from typing import Any

from .retrieval import HybridRerankingRetriever


def search_knowledge_base(
    query: str,
    retriever: HybridRerankingRetriever,
    top_k: int = 5,
) -> list[dict[str, Any]]:
    """Search the gems and jewellery knowledge base for relevant evidence."""

    cleaned_query = query.strip()

    if not cleaned_query:
        raise ValueError("The search query must not be empty.")

    if isinstance(top_k, bool) or not isinstance(top_k, int):
        raise ValueError("top_k must be an integer.")

    if not 1 <= top_k <= 8:
        raise ValueError("top_k must be between 1 and 8.")

    results = retriever.search(cleaned_query, top_k=top_k)

    evidence = []

    for chunk, score in results:
        evidence.append(
            {
                "chunk_id": chunk.chunk_id,
                "document_id": chunk.document_id,
                "title": chunk.title,
                "source_path": chunk.source_path,
                "source_url": chunk.source_url,
                "source_type": chunk.source_type,
                "page_number": chunk.page_number,
                "fetched_at": chunk.fetched_at,
                "score": round(float(score), 4),
                "text": chunk.text,
            }
        )

    return evidence