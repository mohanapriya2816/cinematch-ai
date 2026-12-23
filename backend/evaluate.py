"""Precision@3: of the top 3 results, how many share a genre with the chosen movie?
Only description-based methods are compared, because they never see the genre."""
import time
from pathlib import Path
from models.recommendation_engine import RecommendationEngine

engine = RecommendationEngine(Path(__file__).parent / "data" / "movies.csv")
methods = {"TF-IDF": {"tfidf": 1, "semantic": 0, "genre": 0, "people": 0}}
if engine.model:
    methods["Semantic"] = {"tfidf": 0, "semantic": 1, "genre": 0, "people": 0}

for name, weights in methods.items():
    engine.weights = weights
    start = time.perf_counter()
    total = 0
    for i in range(len(engine.movies)):
        top = engine.recommend(i, 3)
        total += sum(bool(engine.genres[i] & engine.genres[r["id"]]) for r in top) / 3
    ms = (time.perf_counter() - start) * 1000 / len(engine.movies)
    print(f"{name}: Precision@3 = {total / len(engine.movies):.2f}, {ms:.2f} ms per request")
print("Note: 15 movies is too few for reliable accuracy figures.")
