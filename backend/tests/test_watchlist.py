import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config

FIXTURE = Path(__file__).parent / "fixtures" / "movies.csv"
from app import create_app
from models.recommendation_engine import RecommendationEngine
from services.tmdb_service import PosterService


class WatchlistTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()          # never touch the real database
        self.addCleanup(folder.cleanup)
        self.db = Path(folder.name) / "test.db"
        self.engine = RecommendationEngine(FIXTURE, use_semantic=False)
        self.client = self.make_client()

    def make_client(self):
        return create_app(self.engine, self.db, PosterService("")).test_client()

    def saved(self, client=None):
        movies = (client or self.client).get("/api/watchlist").get_json()["movies"]
        return [m["id"] for m in movies]

    def test_add_duplicate_persist_remove(self):
        self.assertEqual(self.client.post("/api/watchlist", json={"movie_id": 3}).status_code, 201)
        self.assertEqual(self.client.post("/api/watchlist", json={"movie_id": 3}).status_code, 409)
        self.assertEqual(self.saved(self.make_client()), [3])      # survives a restart
        self.assertEqual(self.client.delete("/api/watchlist/3").status_code, 204)
        self.assertEqual(self.client.delete("/api/watchlist/3").status_code, 404)
        self.assertEqual(self.saved(), [])

    def test_bad_input(self):
        for body in [None, {}, [], {"movie_id": "3"}, {"movie_id": True}]:
            self.assertEqual(self.client.post("/api/watchlist", json=body).status_code, 400, body)
        self.assertEqual(self.client.post("/api/watchlist", json={"movie_id": 999}).status_code, 404)

    def test_missing_tmdb_key(self):
        with mock.patch("services.tmdb_service.urlopen") as call:
            self.assertEqual(PosterService("").poster("Titanic"), "")
        call.assert_not_called()

    def test_tmdb_success_and_failure(self):
        reply = io.BytesIO(b'{"results": [{"poster_path": "/a.jpg"}]}')
        with mock.patch("services.tmdb_service.urlopen", return_value=reply):
            self.assertTrue(PosterService("k").poster("Titanic").endswith("/a.jpg"))
        with mock.patch("services.tmdb_service.urlopen", side_effect=OSError):
            self.assertEqual(PosterService("k").poster("Titanic"), "")

    def test_omdb_tries_the_official_title(self):
        replies = [io.BytesIO(b'{"Response": "False"}'),
                   io.BytesIO(b'{"Poster": "https://example.com/c.jpg"}')]
        with mock.patch("services.tmdb_service.urlopen", side_effect=replies) as call:
            url = PosterService(omdb_key="k").poster("Conjuring", "2013")
        self.assertEqual(url, "https://example.com/c.jpg")
        self.assertIn("t=The+Conjuring", call.call_args[0][0])


if __name__ == "__main__":
    unittest.main()
