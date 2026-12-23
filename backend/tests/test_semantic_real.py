"""Uses the real Sentence Transformers model. Skipped if it cannot be loaded."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config

FIXTURE = Path(__file__).parent / "fixtures" / "movies.csv"
from models.recommendation_engine import RecommendationEngine


class RealModelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = RecommendationEngine(FIXTURE)
        if cls.engine.model is None:
            raise unittest.SkipTest("real model not available")

    def test_finds_meaning_without_the_same_words(self):
        top = [r["title"] for r in self.engine.search("scary supernatural spirits", 3)]
        self.assertTrue({"Conjuring", "Annabelle"} & set(top), top)

    def test_hybrid_ranking(self):
        results = self.engine.recommend(self.engine.find("Interstellar"), 3)
        self.assertEqual(results[0]["title"], "Gravity")


if __name__ == "__main__":
    unittest.main()
