from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from fastembed import TextEmbedding
from fastembed.rerank.cross_encoder import TextCrossEncoder

from .ingestion import DocumentChunk


class TfidfRetriever:
    def __init__(self, chunks: list[DocumentChunk]):
        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            stop_words="english",
        )

        if chunks:
            chunk_texts = [chunk.text for chunk in chunks]
            self.chunk_vectors = self.vectorizer.fit_transform(chunk_texts)
        else:
            self.chunk_vectors = None

    def search(
        self,
        query: str,
        top_k: int = 3,
    ) -> list[tuple[DocumentChunk, float]]:
        if not query.strip() or top_k < 1 or self.chunk_vectors is None:
            return []

        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(
            query_vector,
            self.chunk_vectors,
        ).flatten()

        ranked_indices = scores.argsort()[::-1][:top_k]

        return [
            (self.chunks[index], float(scores[index]))
            for index in ranked_indices
            if scores[index] > 0
        ]

class EmbeddingRetriever:
    MODEL_NAME = "BAAI/bge-small-en-v1.5"

    def __init__(self, chunks: list[DocumentChunk]):
        self.chunks = chunks
        self.model: TextEmbedding | None = None
        self.chunk_vectors = []

        if chunks:
            self.model = TextEmbedding(model_name=self.MODEL_NAME)
            self.chunk_vectors = list(
                self.model.passage_embed([chunk.text for chunk in chunks])
            )

    def search(
        self,
        query: str,
        top_k: int = 3,
    ) -> list[tuple[DocumentChunk, float]]:
        if (
            not query.strip()
            or top_k < 1
            or self.model is None
            or not self.chunk_vectors
        ):
            return []

        query_vector = next(iter(self.model.query_embed([query])))
        scores = cosine_similarity(
            query_vector.reshape(1, -1),
            self.chunk_vectors,
        ).flatten()

        ranked_indices = scores.argsort()[::-1][:top_k]

        return [
            (self.chunks[index], float(scores[index]))
            for index in ranked_indices
        ]

class HybridRerankingRetriever:
    RERANKER_MODEL = "Xenova/ms-marco-MiniLM-L-6-v2"

    def __init__(
        self,
        chunks: list[DocumentChunk],
        candidate_k: int = 20,
    ):
        if candidate_k < 1:
            raise ValueError("candidate_k must be at least 1")

        self.chunks = chunks
        self.candidate_k = candidate_k
        self.tfidf_retriever = TfidfRetriever(chunks)
        self.embedding_retriever = EmbeddingRetriever(chunks)
        self.reranker = (
            TextCrossEncoder(model_name=self.RERANKER_MODEL)
            if chunks
            else None
        )

    def search(
        self,
        query: str,
        top_k: int = 3,
    ) -> list[tuple[DocumentChunk, float]]:
        if (
            not query.strip()
            or top_k < 1
            or not self.chunks
            or self.reranker is None
        ):
            return []

        candidates_by_id = {}

        for retriever in (
            self.tfidf_retriever,
            self.embedding_retriever,
        ):
            results = retriever.search(query, top_k=self.candidate_k)
            for chunk, _ in results:
                candidates_by_id[chunk.chunk_id] = chunk

        candidates = list(candidates_by_id.values())
        if not candidates:
            return []

        scores = list(
            self.reranker.rerank(
                query,
                [chunk.text for chunk in candidates],
            )
        )

        if len(scores) != len(candidates):
            raise ValueError(
                "The reranker returned a different number of scores "
                "than candidate chunks."
            )

        ranked_results = sorted(
            zip(candidates, scores),
            key=lambda item: float(item[1]),
            reverse=True,
        )

        return [
            (chunk, float(score))
            for chunk, score in ranked_results[:top_k]
        ]