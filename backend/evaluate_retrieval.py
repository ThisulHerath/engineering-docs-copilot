import json
from pathlib import Path

from app.ingestion import DocumentChunk
from app.retrieval import EmbeddingRetriever, TfidfRetriever


BACKEND_DIRECTORY = Path(__file__).resolve().parent
CHUNKS_FILE = BACKEND_DIRECTORY / "data" / "processed_chunks.json"
CASES_FILE = (
    BACKEND_DIRECTORY / "data" / "evaluation" / "retrieval_cases.json"
)


def evaluate_retriever(name, retriever, cases):
    hit_at_1 = 0
    hit_at_3 = 0
    reciprocal_ranks = []

    print(f"\n{name}")

    for case in cases:
        # Retrieve the full ranked list to find relevant chunks below rank 3.
        results = retriever.search(
            case["query"],
            top_k=len(retriever.chunks),
        )
        relevant_ids = set(case["relevant_chunk_ids"])

        first_relevant_rank = next(
            (
                rank
                for rank, (chunk, _) in enumerate(results, start=1)
                if chunk.chunk_id in relevant_ids
            ),
            None,
        )

        if first_relevant_rank == 1:
            hit_at_1 += 1

        if first_relevant_rank is not None and first_relevant_rank <= 3:
            hit_at_3 += 1
            reciprocal_ranks.append(1 / first_relevant_rank)
        else:
            reciprocal_ranks.append(0)

        if first_relevant_rank is None:
            rank_label = "not retrieved"
        elif first_relevant_rank > 3:
            rank_label = f"{first_relevant_rank} (outside top 3)"
        else:
            rank_label = str(first_relevant_rank)

        print(f"Relevant result rank: {rank_label} | {case['query']}")

        if first_relevant_rank is None or first_relevant_rank > 3:
            print("Top 3 candidates:")
            if not results:
                print("  No results returned.")
            else:
                for rank, (chunk, score) in enumerate(results[:3], start=1):
                    preview = " ".join(chunk.text.split())[:180]
                    print(
                        f"  {rank}. {chunk.chunk_id} "
                        f"score={score:.4f}: {preview}"
                    )

    case_count = len(cases)

    print(f"Questions evaluated: {case_count}")
    print(f"Hit@1: {hit_at_1 / case_count:.1%}")
    print(f"Hit@3: {hit_at_3 / case_count:.1%}")
    print(f"MRR@3: {sum(reciprocal_ranks) / case_count:.3f}")


def main():
    raw_chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    chunks = [DocumentChunk(**chunk) for chunk in raw_chunks]
    cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))

    if not cases:
        raise ValueError("The retrieval evaluation set is empty.")

    print("Building TF-IDF retriever...")
    tfidf_retriever = TfidfRetriever(chunks)
    evaluate_retriever("TF-IDF", tfidf_retriever, cases)

    print("\nBuilding FastEmbed retriever...")
    embedding_retriever = EmbeddingRetriever(chunks)
    evaluate_retriever(
        "FastEmbed dense embeddings",
        embedding_retriever,
        cases,
    )


if __name__ == "__main__":
    main()