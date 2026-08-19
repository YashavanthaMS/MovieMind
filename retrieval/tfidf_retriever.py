from pathlib import Path
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class TfidfRetriever:
    """Simple TF-IDF passage retriever."""

    def __init__(self, document_path: str):
        self.document_path = Path(document_path)
        self.passages = self._load_passages()
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            stop_words="english",
            ngram_range=(1, 2)
        )
        self.matrix = self.vectorizer.fit_transform(self.passages)

    def _load_passages(self):
        text = self.document_path.read_text(encoding="utf-8")
        return [p.strip() for p in re.split(r"\n+", text) if p.strip()]

    def retrieve(self, query: str, top_k: int = 3):
        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.matrix)[0]
        adjusted_scores = scores.copy()
        normalized_query = query.lower()

        # Prefer the passage whose title is explicitly named in the question.
        for index, passage in enumerate(self.passages):
            title = passage.split(" is ", 1)[0].strip().lower()
            if title and title in normalized_query:
                adjusted_scores[index] += 0.5

        ranked = adjusted_scores.argsort()[::-1][:top_k]

        results = []
        for idx in ranked:
            results.append({
                "passage": self.passages[idx],
                "score": float(scores[idx])
            })
        return results
