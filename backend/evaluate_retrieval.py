import json
from pathlib import Path

from app.ingestion import chunk_documents, load_markdown_documents
from app.retrieval import TfidfRetriever


BACKEND_DIRECTORY = Path(__file__).resolve().parent
DOCUMENTS_DIRECTORY = BACKEND_DIRECTORY / "data" / "documents"
CASES_FILE = BACKEND_DIRECTORY / "data" / "evaluation" / "retrieval_cases.json"


def main():
    documents = load_markdown_documents(DOCUMENTS_DIRECTORY)
    chunks = chunk_documents(documents)
    retriever = TfidfRetriever(chunks)
    cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))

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

    case_count = len(cases)

    print(f"Questions evaluated: {case_count}")
    print(f"Hit@1: {hit_at_1 / case_count:.1%}")
    print(f"Hit@3: {hit_at_3 / case_count:.1%}")
    print(f"MRR@3(Mean Reciprocal Rank): {sum(reciprocal_ranks) / case_count:.3f}")


if __name__ == "__main__":
    main()