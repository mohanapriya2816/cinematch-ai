import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config

FIXTURE = Path(__file__).parent / "fixtures" / "movies.csv"
from app import create_app
from models.recommendation_engine import RecommendationEngine
from services.tmdb_service import PosterService


class ApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        engine = RecommendationEngine(FIXTURE, use_semantic=False)
        folder = tempfile.TemporaryDirectory()      # never touch your real data or key
        cls.addClassCleanup(folder.cleanup)
        app = create_app(engine, Path(folder.name) / "test.db", PosterService(""))
        cls.client = app.test_client()

    def get(self, url):
        response = self.client.get(url)
        return response.status_code, response.get_json()

    def test_good_requests(self):
        for url in ["/api/health", "/api/movies", "/api/genres", "/api/movies/0",
                    "/api/recommendations/0", "/api/recommendations/search?q=space"]:
            self.assertEqual(self.get(url)[0], 200, url)

    def test_website_is_allowed_to_call_the_api(self):
        site = "http://localhost:5173"
        response = self.client.options("/api/watchlist/0", headers={
            "Origin": site, "Access-Control-Request-Method": "DELETE"})
        self.assertEqual(response.headers.get("Access-Control-Allow-Origin"), site)
        self.assertIn("DELETE", response.headers.get("Access-Control-Allow-Methods", ""))
        other = self.client.get("/api/health", headers={"Origin": "http://example.com"})
        self.assertIsNone(other.headers.get("Access-Control-Allow-Origin"))

    def test_search_and_suggestions(self):
        self.assertEqual(self.get("/api/movies/search?q=interstellar")[1]["results"][0]["title"], "Interstellar")
        self.assertIn("Interstellar", self.get("/api/movies/search?q=intersteller")[1]["suggestions"])

    def test_limit_and_genre(self):
        self.assertEqual(len(self.get("/api/recommendations/0?limit=3")[1]["results"]), 3)
        horror = self.get("/api/movies?genre=horror")[1]["movies"]
        self.assertEqual([m["title"] for m in horror], ["Conjuring", "Annabelle"])

    def test_errors(self):
        cases = {"/api/movies/999": 404, "/api/recommendations/999": 404, "/api/nothing": 404,
                 "/api/movies/search": 400, "/api/recommendations/0?limit=abc": 400,
                 "/api/recommendations/0?limit=0": 400}
        for url, status in cases.items():
            code, body = self.get(url)
            self.assertEqual(code, status, url)
            self.assertIn("error", body)


if __name__ == "__main__":
    unittest.main()
