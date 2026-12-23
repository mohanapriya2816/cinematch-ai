import io
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from add_movies import add_movies
from models.data_loader import load_movies

FIXTURE = Path(__file__).parent / "fixtures" / "movies.csv"


class AddMovieTests(unittest.TestCase):
    def test_adds_once_and_skips_duplicates_and_unknown(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = Path(folder.name) / "movies.csv"
        shutil.copy(FIXTURE, path)
        replies = [
            io.BytesIO(b'{"Response":"True","Title":"Test Film","Plot":"A test.","Genre":"Sci-Fi, Drama",'
                       b'"Director":"A","Actors":"B, C","Year":"2000","Poster":"N/A"}'),
            io.BytesIO(b'{"Response":"False"}'),
        ]
        with mock.patch("services.tmdb_service.urlopen", side_effect=replies):
            add_movies(["Test Film", "The Titanic", "Nothing"], path, "k")
        movies = load_movies(path)
        self.assertEqual(len(movies), 16)
        self.assertEqual(movies.iloc[-1]["genre"], "Science Fiction|Drama")
        self.assertEqual(movies.iloc[-1]["poster_url"], "")


if __name__ == "__main__":
    unittest.main()
