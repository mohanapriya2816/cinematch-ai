"""Optional posters from OMDb or TMDB. Without a key, or on any error, returns ""."""
import json
from urllib.parse import urlencode
from urllib.request import urlopen


# Dataset titles that differ from the official ones
OFFICIAL_TITLES = {"Fast and Furious": "The Fast and the Furious"}


def fetch_json(url, params):
    with urlopen(url + "?" + urlencode(params), timeout=5) as response:
        return json.load(response)


class PosterService:
    def __init__(self, api_key="", omdb_key=""):
        self.api_key = api_key          # TMDB
        self.omdb_key = omdb_key        # used first when present
        self.cache = {}                 # ask only once per movie

    def poster(self, title, year=""):
        if not (self.api_key or self.omdb_key):
            return ""
        if (title, year) not in self.cache:
            try:
                find = self._omdb if self.omdb_key else self._tmdb
                self.cache[(title, year)] = find(title, year)
            except Exception as error:     # never print the URL: it holds the key
                print(f"No poster for {title} ({type(error).__name__})")
                self.cache[(title, year)] = ""
        return self.cache[(title, year)]

    def _omdb(self, title, year):
        name = OFFICIAL_TITLES.get(title, title)
        for attempt in (name, f"The {name}"):     # "Conjuring" is "The Conjuring"
            params = {"apikey": self.omdb_key, "t": attempt}
            if year:
                params["y"] = year
            data = fetch_json("https://www.omdbapi.com/", params)
            poster = data.get("Poster", "")
            if poster.startswith("https://"):
                return poster
        print(f"OMDb has no poster for {title}")
        return ""

    def _tmdb(self, title, year):
        params = {"api_key": self.api_key, "query": title}
        if year:
            params["year"] = year
        path = fetch_json("https://api.themoviedb.org/3/search/movie", params)["results"][0]["poster_path"]
        return f"https://image.tmdb.org/t/p/w500{path}" if path else ""
