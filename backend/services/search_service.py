"""Title / keyword / genre search, with suggestions for spelling mistakes."""
from difflib import get_close_matches


class SearchService:
    def __init__(self, movie_service):
        self.movie_service = movie_service

    def search(self, query):
        q = query.lower()
        ranked = []
        for movie in self.movie_service.all():
            title = movie["title"].lower()
            other = " ".join([movie["description"], *movie["genre"],
                              *movie["cast"], *movie["director"]]).lower()
            if q in title:
                ranked.append((0, movie))      # title matches come first
            elif q in other:
                ranked.append((1, movie))
        return [movie for _, movie in sorted(ranked, key=lambda pair: pair[0])]

    def suggest(self, query):
        titles = {m["title"].lower(): m["title"] for m in self.movie_service.all()}
        close = get_close_matches(query.lower(), list(titles), n=3, cutoff=0.5)
        return [titles[t] for t in close]
