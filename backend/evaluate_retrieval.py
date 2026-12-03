import json
from pathlib import Path

from app.ingestion import DocumentChunk
from app.retrieval import TfidfRetriever


BACKEND_DIRECTORY = Path(__file__).resolve().parent
CHUNKS_FILE = BACKEND_DIRECTORY / "data" / "processed_chunks.json"
CASES_FILE = (
    BACKEND_DIRECTORY / "data" / "evaluation" / "retrieval_cases.json"
)


def main():
    raw_chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    chunks = [DocumentChunk(**chunk) for chunk in raw_chunks]
    cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))

    if not cases:
        raise ValueError("The retrieval evaluation set is empty.")

    known_chunk_ids = {chunk.chunk_id for chunk in chunks}

    for case in cases:
        unknown_ids = set(case["relevant_chunk_ids"]) - known_chunk_ids
        if unknown_ids:
            raise ValueError(
                f"Unknown relevant chunk IDs for query "
                f"{case['query']!r}: {sorted(unknown_ids)}"
            )

    retriever = TfidfRetriever(chunks)
    hit_at_1 = 0
    hit_at_3 = 0
    reciprocal_ranks = []

    for case in cases:
        results = retriever.search(case["query"], top_k=3)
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

        if first_relevant_rank is not None:
            hit_at_3 += 1
            reciprocal_ranks.append(1 / first_relevant_rank)
        else:
            reciprocal_ranks.append(0)

        rank_label = (
            str(first_relevant_rank)
            if first_relevant_rank is not None
            else "not in top 3"
        )
        print(f"Relevant result rank: {rank_label} | {case['query']}")

    case_count = len(cases)

    print(f"\nQuestions evaluated: {case_count}")
    print(f"Hit@1: {hit_at_1 / case_count:.1%}")
    print(f"Hit@3: {hit_at_3 / case_count:.1%}")
    print(f"MRR@3: {sum(reciprocal_ranks) / case_count:.3f}")


if __name__ == "__main__":
    main()