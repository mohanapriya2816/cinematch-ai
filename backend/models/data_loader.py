"""Loads movies.csv. Only title and description are required."""
import pandas as pd

REQUIRED = ["title", "description"]
OPTIONAL = ["genre", "director", "cast", "keywords", "release_year", "poster_url"]


def load_movies(path):
    df = pd.read_csv(path, dtype=str)
    df.columns = [c.strip().lower() for c in df.columns]
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError(f"movies.csv is missing columns: {missing}")
    for column in OPTIONAL:
        if column not in df.columns:
            df[column] = ""          # add it empty so later code never crashes
    df = df.fillna("")
    df = df[(df["title"].str.strip() != "") & (df["description"].str.strip() != "")]
    if df.empty:
        raise ValueError("movies.csv has no usable rows")
    return df.reset_index(drop=True)


def split_values(text):
    """'Action|Drama' -> {'action', 'drama'}"""
    return {part.strip().lower() for part in text.split("|") if part.strip()}
