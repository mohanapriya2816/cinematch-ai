import io
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app
from models.recommendation_engine import RecommendationEngine
from services.tmdb_service import PosterService

FIXTURE = Path(__file__).parent / "fixtures" / "movies.csv"
FILM = {"Response": "True", "Title": "Test Film", "Plot": "Astronauts in space.",
        "Genre": "Sci-Fi", "Director": "A", "Actors": "B", "Year": "2001", "Poster": "N/A"}


def replies(*items):
    return mock.patch("services.tmdb_service.urlopen",
                      side_effect=[io.BytesIO(json.dumps(i).encode()) for i in items])


class OnlineTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        folder = Path(folder.name)
        shutil.copy(FIXTURE, folder / "movies.csv")
        engine = RecommendationEngine(folder / "movies.csv", use_semantic=False)
        self.client = create_app(engine, folder / "w.db", PosterService(""), "k").test_client()

    def add(self):
        return self.client.post("/api/online/add", json={"imdb_id": "tt1234567"})

    def test_search(self):
        found = {"Response": "True", "Search": [{"imdbID": "tt1", "Title": "X", "Year": "2000", "Poster": "N/A"}]}
        with replies(found):
            body = self.client.get("/api/online/search?q=x").get_json()
        self.assertEqual(body["results"][0]["title"], "X")

    def test_added_movie_works_without_restart(self):
        with replies(FILM, FILM):
            first, second = self.add(), self.add()
        self.assertEqual((first.status_code, second.status_code), (201, 200))
        movie_id = first.get_json()["movie"]["id"]
        self.assertEqual(movie_id, 15)
        self.assertEqual(self.client.get("/api/recommendations/15").status_code, 200)
        self.assertEqual(self.client.get("/api/health").get_json()["movies"], 16)

    def test_remake_gets_the_year(self):
        with replies({**FILM, "Title": "Titanic", "Year": "1953"}):
            self.assertEqual(self.add().get_json()["movie"]["title"], "Titanic (1953)")

    def test_failures(self):
        self.assertEqual(self.client.post("/api/online/add", json={"imdb_id": "abc"}).status_code, 400)
        with replies({**FILM, "Plot": "N/A"}):
            self.assertEqual(self.add().status_code, 422)
        with mock.patch("services.tmdb_service.urlopen", side_effect=OSError):
            self.assertEqual(self.add().status_code, 502)


if __name__ == "__main__":
    unittest.main()
