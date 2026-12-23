"""Hybrid movie recommender: words + meaning + genre + people."""
import copy

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .data_loader import load_movies, split_values

WEIGHTS = {"tfidf": 0.25, "semantic": 0.40, "genre": 0.25, "people": 0.10}


def overlap(a, b):
    """Jaccard similarity: shared items / all items (0 to 1)."""
    return len(a & b) / len(a | b) if a and b else 0.0


class RecommendationEngine:
    def __init__(self, csv_path, use_semantic=True, weights=None):
        self.csv_path = csv_path
        self.weights = dict(weights or WEIGHTS)
        self.model = None
        if use_semantic:
            self._load_model()
        self._build()

    def reload(self):
        """Re-read the CSV (after adding a movie) without loading the model again."""
        fresh = copy.copy(self)
        fresh._build()
        self.__dict__.update(fresh.__dict__)     # swap in the finished data

    def _build(self):
        self.movies = load_movies(self.csv_path)

        # Version 1 method: TF-IDF, then cosine similarity.
        # stop_words ignores filler words such as "the" and "a".
        self.vectorizer = TfidfVectorizer(stop_words="english")
        text = self.movies["description"] + " " + self.movies["keywords"].str.replace("|", " ")
        self.tfidf = self.vectorizer.fit_transform(text)
        self.tfidf_sim = cosine_similarity(self.tfidf)

        self.genres = [split_values(x) for x in self.movies["genre"]]
        self.people = [split_values(d) | split_values(c)
                       for d, c in zip(self.movies["director"], self.movies["cast"])]

        if self.model is not None:       # embeddings are computed once, not per request
            self.embeddings = self.model.encode(self.movies["description"].tolist())
            self.semantic_sim = cosine_similarity(self.embeddings)

    def _load_model(self):
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer("all-MiniLM-L6-v2")
        except Exception as error:
            print(f"Semantic model unavailable, using TF-IDF instead ({type(error).__name__})")

    def find(self, title):
        """Return the row number of a movie, or None."""
        matches = self.movies.index[self.movies["title"].str.lower() == title.strip().lower()]
        return int(matches[0]) if len(matches) else None

    def recommend(self, movie_id, top_n=10):
        if not 0 <= movie_id < len(self.movies):
            raise IndexError("Unknown movie id")
        results = []
        for other in range(len(self.movies)):
            if other == movie_id:           # never recommend the movie itself
                continue
            scores = {"tfidf": max(float(self.tfidf_sim[movie_id, other]), 0.0)}
            if self.model is not None:
                scores["semantic"] = max(float(self.semantic_sim[movie_id, other]), 0.0)
            if self.genres[movie_id]:
                scores["genre"] = overlap(self.genres[movie_id], self.genres[other])
            if self.people[movie_id]:
                scores["people"] = overlap(self.people[movie_id], self.people[other])

            # Share the weights among the scores that exist
            total = sum(self.weights[k] for k in scores)
            final = sum(self.weights[k] * v for k, v in scores.items()) / total if total else 0.0
            results.append(self._result(other, final, self._explain(movie_id, other, scores)))
        results.sort(key=lambda r: r["score"], reverse=True)
        return results[:max(top_n, 0)]

    def search(self, query, top_n=10):
        """Natural-language search: by meaning if possible, otherwise by words."""
        if not query.strip():
            return []
        if self.model is not None:
            scores = cosine_similarity(self.model.encode([query]), self.embeddings)[0]
            reason = "Close in meaning to your search"
        else:
            scores = cosine_similarity(self.vectorizer.transform([query]), self.tfidf)[0]
            reason = "Shares words with your search"
        order = scores.argsort()[::-1][:max(top_n, 0)]
        return [self._result(int(i), float(scores[i]), [reason]) for i in order if scores[i] > 0]

    def _result(self, i, score, reasons):
        return {"id": i, "title": self.movies.at[i, "title"],
                "score": round(score, 3), "reasons": reasons}

    def _explain(self, a, b, scores):
        """Only give reasons that the numbers actually support."""
        reasons = []
        shared_genres = self.genres[a] & self.genres[b]
        shared_people = self.people[a] & self.people[b]
        if shared_genres:
            reasons.append("Matching genre: " + ", ".join(sorted(shared_genres)).title())
        if shared_people:
            reasons.append("Same cast or director: " + ", ".join(sorted(shared_people)).title())
        if scores["tfidf"] >= 0.10:
            reasons.append("Similar words in description")
        if scores.get("semantic", 0) >= 0.35:
            reasons.append("Similar in meaning")
        return reasons or ["Weak match"]
