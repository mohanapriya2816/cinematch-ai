"""Finds movies on OMDb and saves the chosen one to the CSV."""
import os
import shutil
import threading

import pandas as pd

from services.tmdb_service import OFFICIAL_TITLES, fetch_json

OMDB = "https://www.omdbapi.com/"
GENRES = {"Sci-Fi": "Science Fiction"}
COLUMNS = ["title", "description", "genre", "director", "cast", "release_year", "poster_url"]


class OnlineError(Exception):
    def __init__(self, message, status):
        super().__init__(message)
        self.status = status


def title_key(title):
    """So that "Conjuring" and "The Conjuring" count as the same movie."""
    return OFFICIAL_TITLES.get(title, title).strip().lower().removeprefix("the ")


def clean(value):
    return "" if value == "N/A" else value


def to_row(data):
    def split(name):
        return [v.strip() for v in clean(data.get(name, "")).split(",") if v.strip()]
    return {
        "title": data["Title"],
        "description": clean(data.get("Plot", "")),
        "genre": "|".join(GENRES.get(g, g) for g in split("Genre")),
        "director": "|".join(split("Director")),
        "cast": "|".join(split("Actors")),
        "release_year": clean(data.get("Year", "")),
        "poster_url": clean(data.get("Poster", "")),
    }


class OnlineService:
    def __init__(self, engine, omdb_key):
        self.engine, self.key = engine, omdb_key
        self.lock = threading.Lock()          # only one save at a time

    def _ask(self, params):
        if not self.key:
            raise OnlineError("Online search needs OMDB_API_KEY in backend/.env", 503)
        try:
            return fetch_json(OMDB, {"apikey": self.key, **params})
        except Exception:                     # never show the URL: it holds the key
            raise OnlineError("Could not reach OMDb. Check your internet and key.", 502)

    def search(self, query):
        data = self._ask({"s": query, "type": "movie"})
        if data.get("Response") != "True":
            message = data.get("Error", "")
            if message == "Movie not found!":
                return []
            if message == "Too many results.":
                raise OnlineError("Too many results. Type more of the title.", 400)
            raise OnlineError("OMDb could not complete the search.", 502)
        return [{"imdb_id": m["imdbID"], "title": m["Title"], "year": clean(m.get("Year", "")),
                 "poster_url": clean(m.get("Poster", ""))} for m in data["Search"]]

    def add(self, imdb_id):
        """Returns (movie id, True if it was newly added)."""
        data = self._ask({"i": imdb_id, "plot": "full"})
        if data.get("Response") != "True":
            raise OnlineError("Movie not found on OMDb", 404)
        row = to_row(data)
        if not row["description"]:
            raise OnlineError("OMDb has no story for this movie, so it cannot be recommended", 422)

        with self.lock:
            movies = self.engine.movies
            for i, (title, year) in enumerate(zip(movies["title"], movies["release_year"])):
                plain = title.removesuffix(f" ({year})")
                if title_key(plain) == title_key(row["title"]) and year == row["release_year"]:
                    return i, False
            if self.engine.find(row["title"]) is not None:      # a remake with the same name
                row["title"] = f"{row['title']} ({row['release_year']})"
            try:
                self._save(row)
                self.engine.reload()
            except OSError:
                raise OnlineError("Could not save. Close movies.csv in Excel and try again.", 500)
            return self.engine.find(row["title"]), True

    def _save(self, row):
        path = self.engine.csv_path
        saved = pd.read_csv(path, dtype=str).fillna("")
        saved.columns = [c.strip().lower() for c in saved.columns]
        shutil.copy(path, f"{path}.backup")
        updated = pd.concat([saved, pd.DataFrame([row], columns=COLUMNS)]).fillna("")
        updated.to_csv(f"{path}.tmp", index=False)
        os.replace(f"{path}.tmp", path)       # never leaves a half-written file
