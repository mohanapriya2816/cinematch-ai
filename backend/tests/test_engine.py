import sys
import unittest
from pathlib import Path
from unittest import mock

BACKEND = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND))
from models.recommendation_engine import RecommendationEngine

NEW = BACKEND / "tests" / "fixtures" / "movies.csv"
OLD = BACKEND.parent / "legacy" / "movies.csv"


class EngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = RecommendationEngine(NEW, use_semantic=False)

    def test_original_two_column_csv_works(self):
        old = RecommendationEngine(OLD, use_semantic=False)
        self.assertEqual(len(old.movies), 15)
        self.assertEqual(len(old.recommend(0)), 10)

    def test_find_movie(self):
        self.assertIsNotNone(self.engine.find("  interstellar "))
        self.assertIsNone(self.engine.find("No Such Film"))

    def test_selected_movie_is_excluded_and_results_sorted(self):
        for i in range(15):
            results = self.engine.recommend(i, 20)
            self.assertEqual(len(results), 14)
            self.assertNotIn(i, [r["id"] for r in results])
            scores = [r["score"] for r in results]
            self.assertEqual(scores, sorted(scores, reverse=True))
            self.assertTrue(all(0 <= s <= 1 for s in scores))

    def test_bad_id(self):
        with self.assertRaises(IndexError):
            self.engine.recommend(99)

    def test_fallback_when_model_cannot_load(self):
        with mock.patch.dict(sys.modules, {"sentence_transformers": None}):
            engine = RecommendationEngine(NEW)
        self.assertIsNone(engine.model)
        self.assertTrue(engine.search("astronauts in space"))

    def test_semantic_and_hybrid_with_stand_in_model(self):
        """A fake model checks the maths without downloading the real one."""
        class FakeModel:
            def __init__(self, name): pass
            def encode(self, texts):
                return [[1.0, float("space" in t.lower() or "astronaut" in t.lower())] for t in texts]
        fake = mock.Mock(SentenceTransformer=FakeModel)
        with mock.patch.dict(sys.modules, {"sentence_transformers": fake}):
            engine = RecommendationEngine(NEW)
        self.assertIsNotNone(engine.model)
        top = engine.recommend(engine.find("Interstellar"), 3)
        self.assertEqual(top[0]["title"], "Gravity")
        self.assertIn("Similar in meaning", top[0]["reasons"])
        self.assertIn(engine.search("space", 3)[0]["title"], ["Interstellar", "Gravity", "Toy Story"])

    def test_empty_search(self):
        self.assertEqual(self.engine.search("   "), [])


if __name__ == "__main__":
    unittest.main()
