import json
from pathlib import Path

from app.ingestion import DocumentChunk
from app.retrieval import EmbeddingRetriever, TfidfRetriever
from fastembed.rerank.cross_encoder import TextCrossEncoder


BACKEND_DIRECTORY = Path(__file__).resolve().parent
CHUNKS_FILE = BACKEND_DIRECTORY / "data" / "processed_chunks.json"
CASES_FILE = (
    BACKEND_DIRECTORY / "data" / "evaluation" / "retrieval_cases.json"
)

CANDIDATE_K = 20
RERANKER_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"


def find_first_relevant_rank(results, relevant_ids):
    return next(
        (
            rank
            for rank, (chunk, _) in enumerate(results, start=1)
            if chunk.chunk_id in relevant_ids
        ),
        None,
    )


def print_top_candidates(results):
    if not results:
        print("  No results returned.")
        return

    for rank, (chunk, score) in enumerate(results[:3], start=1):
        preview = " ".join(chunk.text.split())[:180]
        print(
            f"  {rank}. {chunk.chunk_id} "
            f"score={float(score):.4f}: {preview}"
        )


def evaluate_baseline(name, retriever, cases):
    hit_at_1 = 0
    hit_at_3 = 0
    reciprocal_ranks = []

    print(f"\n{name}")

    for case in cases:
        results = retriever.search(
            case["query"],
            top_k=len(retriever.chunks),
        )
        relevant_ids = set(case["relevant_chunk_ids"])
        rank = find_first_relevant_rank(results, relevant_ids)

        if rank == 1:
            hit_at_1 += 1

        if rank is not None and rank <= 3:
            hit_at_3 += 1
            reciprocal_ranks.append(1 / rank)
        else:
            reciprocal_ranks.append(0)

        if rank is None:
            rank_label = "not retrieved"
        elif rank > 3:
            rank_label = f"{rank} (outside top 3)"
        else:
            rank_label = str(rank)

        print(f"Relevant result rank: {rank_label} | {case['query']}")

        if rank is None or rank > 3:
            print("Top 3 candidates:")
            print_top_candidates(results)

    case_count = len(cases)

    print(f"Questions evaluated: {case_count}")
    print(f"Hit@1: {hit_at_1 / case_count:.1%}")
    print(f"Hit@3: {hit_at_3 / case_count:.1%}")
    print(f"MRR@3: {sum(reciprocal_ranks) / case_count:.3f}")


def evaluate_reranked(cases, tfidf_retriever, embedding_retriever, reranker):
    candidate_hit_count = 0
    reranked_hit_at_3 = 0
    reciprocal_ranks = []

    print("\nTF-IDF + FastEmbed candidates, reranked")

    for case in cases:
        query = case["query"]
        relevant_ids = set(case["relevant_chunk_ids"])
        candidates_by_id = {}

        for retriever in (tfidf_retriever, embedding_retriever):
            results = retriever.search(query, top_k=CANDIDATE_K)

            for chunk, _ in results:
                candidates_by_id[chunk.chunk_id] = chunk

        candidates = list(candidates_by_id.values())
        candidate_ids = set(candidates_by_id)

        if relevant_ids & candidate_ids:
            candidate_hit_count += 1

        candidate_texts = [chunk.text for chunk in candidates]
        scores = list(reranker.rerank(query, candidate_texts))

        if len(scores) != len(candidates):
            raise ValueError(
                "The reranker returned a different number of scores "
                "than candidate chunks."
            )

        reranked_results = sorted(
            zip(candidates, scores),
            key=lambda item: float(item[1]),
            reverse=True,
        )

        rank = find_first_relevant_rank(reranked_results, relevant_ids)

        if rank is not None and rank <= 3:
            reranked_hit_at_3 += 1
            reciprocal_ranks.append(1 / rank)
        else:
            reciprocal_ranks.append(0)

        if rank is None:
            rank_label = "not retrieved"
        elif rank > 3:
            rank_label = f"{rank} (outside top 3)"
        else:
            rank_label = str(rank)

        print(f"Relevant result rank: {rank_label} | {query}")

        if rank is None or rank > 3:
            print("Top 3 after reranking:")
            print_top_candidates(reranked_results)

    case_count = len(cases)

    print(
        "Candidate hit rate "
        f"(union of top {CANDIDATE_K} per retriever): "
        f"{candidate_hit_count}/{case_count} "
        f"({candidate_hit_count / case_count:.1%})"
    )
    print(f"Reranked Hit@3: {reranked_hit_at_3 / case_count:.1%}")
    print(f"Reranked MRR@3: {sum(reciprocal_ranks) / case_count:.3f}")


def main():
    raw_chunks = json.loads(CHUNKS_FILE.read_text(encoding="utf-8"))
    chunks = [DocumentChunk(**chunk) for chunk in raw_chunks]
    cases = json.loads(CASES_FILE.read_text(encoding="utf-8"))

    if not cases:
        raise ValueError("The retrieval evaluation set is empty.")

    print("Building TF-IDF retriever...")
    tfidf_retriever = TfidfRetriever(chunks)
    evaluate_baseline("TF-IDF", tfidf_retriever, cases)

    print("\nBuilding FastEmbed retriever...")
    embedding_retriever = EmbeddingRetriever(chunks)
    evaluate_baseline(
        "FastEmbed dense embeddings",
        embedding_retriever,
        cases,
    )

    print(f"\nLoading reranker: {RERANKER_MODEL}")
    reranker = TextCrossEncoder(model_name=RERANKER_MODEL)

    evaluate_reranked(
        cases,
        tfidf_retriever,
        embedding_retriever,
        reranker,
    )


if __name__ == "__main__":
    main()