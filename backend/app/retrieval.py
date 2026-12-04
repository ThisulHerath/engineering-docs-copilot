from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from fastembed import TextEmbedding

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