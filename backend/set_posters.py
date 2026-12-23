"""Links image files in frontend/public/posters to movies in data/movies.csv.
Name each file after its movie, e.g. titanic.jpg or the-notebook.png.  Run: python set_posters.py"""
from pathlib import Path

import pandas as pd

BACKEND = Path(__file__).resolve().parent
CSV = BACKEND / "data" / "movies.csv"
POSTERS = BACKEND.parent / "frontend" / "public" / "posters"

POSTERS.mkdir(parents=True, exist_ok=True)
files = {f.stem.lower(): f.name for f in POSTERS.iterdir()
         if f.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}}

movies = pd.read_csv(CSV, dtype=str).fillna("")
if "poster_url" not in movies.columns:
    movies["poster_url"] = ""

missing = []
for row, title in movies["title"].items():
    name = title.strip().lower().replace(" ", "-")
    if name in files:
        movies.at[row, "poster_url"] = f"/posters/{files[name]}"
    else:
        missing.append(name)

movies.to_csv(CSV, index=False)
print(f"Linked {len(movies) - len(missing)} of {len(movies)} posters.")
if missing:
    print("No image yet for:", ", ".join(missing))
