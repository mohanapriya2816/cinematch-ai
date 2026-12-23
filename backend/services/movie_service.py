"""Turns rows of the dataset into dictionaries that can be sent as JSON."""
from models.data_loader import split_values

FIELDS = ["title", "description", "genre", "director", "cast", "release_year", "poster_url"]


class MovieService:
    def __init__(self, engine, posters=None):
        self.posters = posters
        self.engine = engine

    @property
    def movies(self):
        return self.engine.movies      # always the latest data

    def get(self, movie_id):
        if not 0 <= movie_id < len(self.movies):
            return None
        row = self.movies.iloc[movie_id]
        movie = {"id": movie_id, **{f: row[f] for f in FIELDS}}
        for field in ("genre", "cast", "director"):
            movie[field] = [v.strip() for v in movie[field].split("|") if v.strip()]
        if self.posters and not movie["poster_url"]:
            movie["poster_url"] = self.posters.poster(movie["title"], movie["release_year"])
        return movie

    def all(self, genre=""):
        movies = [self.get(i) for i in range(len(self.movies))]
        if genre:
            movies = [m for m in movies if genre.lower() in [g.lower() for g in m["genre"]]]
        return movies

    def genres(self):
        """Only genres that really exist in the dataset."""
        found = {}
        for text in self.movies["genre"]:
            for value in text.split("|"):
                if value.strip():
                    found[value.strip().lower()] = value.strip()
        return sorted(found.values())
