"""Adds movies to data/movies.csv using real details from OMDb.
Run:  python add_movies.py            (reads movie_list.txt)
or:   python add_movies.py "Up" "Jaws" """
import shutil
import sys
from pathlib import Path

import pandas as pd

import config
from services.online_service import COLUMNS, clean, title_key as key, to_row
from services.tmdb_service import fetch_json

def add_movies(titles, path, omdb_key):
    movies = pd.read_csv(path, dtype=str).fillna("")
    known = {key(t) for t in movies["title"]}
    rows = []
    for title in titles:
        if key(title) in known:
            print(f"Already there: {title}")
            continue
        try:
            data = fetch_json("https://www.omdbapi.com/",
                              {"apikey": omdb_key, "t": title, "type": "movie", "plot": "full"})
        except Exception as error:      # never print the URL: it holds the key
            print(f"Could not fetch {title} ({type(error).__name__})")
            continue
        if data.get("Response") != "True" or not clean(data.get("Plot", "N/A")):
            print(f"Not found: {title}")
            continue
        row = to_row(data)
        if key(row["title"]) in known:
            print(f"Already there: {row['title']}")
            continue
        rows.append(row)
        known.add(key(row["title"]))
        print(f"Added: {row['title']} ({row['release_year']})")

    if rows:
        shutil.copy(path, f"{path}.backup")          # keep the previous version
        movies = pd.concat([movies, pd.DataFrame(rows, columns=COLUMNS)]).fillna("")
        movies.to_csv(path, index=False)
    print(f"Done: {len(rows)} added, {len(movies)} movies in total.")


if __name__ == "__main__":
    if not config.OMDB_API_KEY:
        sys.exit("Add OMDB_API_KEY to backend/.env first")
    titles = sys.argv[1:] or (Path(__file__).parent / "movie_list.txt").read_text(encoding="utf-8-sig").splitlines()
    add_movies([t.strip() for t in titles if t.strip()], config.DATA_FILE, config.OMDB_API_KEY)
