"""Run:  python try_engine.py            or   python try_engine.py "Titanic" """
import sys
from pathlib import Path
from models.recommendation_engine import RecommendationEngine

engine = RecommendationEngine(Path(__file__).parent / "data" / "movies.csv")
title = sys.argv[1] if len(sys.argv) > 1 else "Interstellar"
movie_id = engine.find(title)
if movie_id is None:
    sys.exit(f"'{title}' is not in the dataset")

print("Mode:", "hybrid with semantic" if engine.model else "without semantic")
print(f"\nBecause you chose {title}:")
for r in engine.recommend(movie_id, 5):
    print(f"  {r['score']:.3f}  {r['title']:<20} {'; '.join(r['reasons'])}")

query = "space exploration and human survival"
print(f"\nSearch: {query}")
for r in engine.search(query, 5):
    print(f"  {r['score']:.3f}  {r['title']}")
