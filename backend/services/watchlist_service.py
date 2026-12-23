"""Watchlist rules. Movies are matched by title, so reordering the CSV is safe."""
from database import db


class WatchlistService:
    def __init__(self, path, engine):
        self.path, self.engine = path, engine
        db.init(path)

    def ids(self):
        rows, _ = db.run(self.path, "SELECT movie_title FROM watchlist ORDER BY id DESC")
        found = [self.engine.find(title) for (title,) in rows]
        return [i for i in found if i is not None]

    def add(self, movie_id, title):
        """False means it was already saved (the UNIQUE rule blocks duplicates)."""
        _, changed = db.run(self.path,
            "INSERT OR IGNORE INTO watchlist (movie_id, movie_title) VALUES (?, ?)",
            (movie_id, title))
        return changed == 1

    def remove(self, title):
        _, changed = db.run(self.path, "DELETE FROM watchlist WHERE movie_title = ?", (title,))
        return changed == 1
