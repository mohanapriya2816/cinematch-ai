# CineMatch AI

A movie discovery app that recommends films by description, meaning, genre, cast and director.

## Version 1 vs Version 2
| | Version 1 (`legacy/`) | Version 2 |
|---|---|---|
| Method | TF-IDF + cosine similarity | Hybrid: TF-IDF, sentence embeddings, genre, cast and director |
| Results | 3 titles | Up to 50 (default 10), with scores and reasons |
| Interface | One Flask page | React app and REST API |
| Extras | None | Local and online search, genre filters, watchlist, posters |

## Features
- Search by title, keyword, actor or genre, with spelling suggestions
- Online search (OMDb): find a movie that is not in the list, add it, and get recommendations without a restart
- Natural-language search, such as "scary ghost house"
- Recommendations with similarity scores and reasons
- Movie details, genre filters and sorting
- Watchlist stored in SQLite on this computer (no accounts or cloud sync)
- Optional posters from OMDb, TMDB or local images; letter placeholders otherwise

## Technology
React, Vite, Tailwind CSS, React Router, Python, Flask, Flask-CORS, Pandas, NumPy,
Scikit-learn, Sentence Transformers (`all-MiniLM-L6-v2`), SQLite.

## Architecture
```mermaid
flowchart LR
  U[Browser: React app] -- JSON over HTTP --> A[Flask API]
  A --> S[Services]
  S --> E[Recommendation engine]
  E --> C[(movies.csv)]
  S --> D[(SQLite watchlist)]
  S -. posters .-> P[OMDb or TMDB]
  S -. online search .-> O[OMDb]
  O -. added movie .-> C
```

## Installation
Needs Python 3.12 and Node.js 20.19+ or 22.12+. Run from the project folder (Windows PowerShell).

### Backend
```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```
Runs at http://127.0.0.1:5000. The first start downloads the model, so stay online.

### Frontend (second terminal)
```powershell
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

## Environment variables
Copy `backend/.env.example` to `backend/.env`. All are optional, but online search needs `OMDB_API_KEY`. Never commit `.env`.

| Name | Purpose |
|---|---|
| `OMDB_API_KEY` | Online search, and posters from omdbapi.com (used first if both keys exist) |
| `TMDB_API_KEY` | Posters from themoviedb.org |
| `MOVIES_CSV` | Path to a different dataset |
| `WATCHLIST_DB` | Path to the watchlist database |

`VITE_API_URL` (set for the frontend) changes the API address.

Local posters: put images such as `the-notebook.jpg` in `frontend/public/posters/`,
then run `python set_posters.py` in `backend`.

This product uses the TMDB API but is not endorsed or certified by TMDB.

## Dataset
`title` and `description` are required. `genre`, `cast`, `director`, `keywords`,
`release_year` and `poster_url` are optional. Separate multiple values with `|`.

## Adding movies
- **On the website:** search on Discover Movies, choose **Search online**, then **Add**.
- **In bulk:** list titles in `backend/movie_list.txt` and run `python add_movies.py`.
- **One or more by name:** `python add_movies.py "Jawan" "Vikram"`.

Movies are saved to `backend/data/movies.csv`; the previous file is kept as `movies.csv.backup`.
A remake with the same name is stored as `Title (Year)` when added from the website.

## API
| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Status, movie count, whether the model loaded |
| GET | `/api/movies?genre=` | All movies, optionally filtered |
| GET | `/api/movies/search?q=` | Search and suggestions |
| GET | `/api/movies/<id>` | Movie details |
| GET | `/api/recommendations/<id>?limit=` | Similar movies (limit 1 to 50) |
| GET | `/api/recommendations/search?q=&limit=` | Natural-language search |
| GET | `/api/genres` | Genres in the dataset |
| GET | `/api/online/search?q=` | Search OMDb |
| POST | `/api/online/add` | Add a movie, with body `{"imdb_id": "tt0816692"}` |
| GET | `/api/watchlist` | Saved movies |
| POST | `/api/watchlist` | Add, with body `{"movie_id": 3}` (409 if already saved) |
| DELETE | `/api/watchlist/<id>` | Remove |

## How recommendations work
1. **TF-IDF** weighs distinctive words in each description.
2. **Sentence embeddings** capture meaning. They are computed at start-up and after a movie is added.
3. **Cosine similarity** compares the vectors.
4. **Genre and people** use shared items divided by all items (Jaccard).
5. **Hybrid score:** meaning 0.40, words 0.25, genre 0.25, people 0.10. Missing signals are
   left out and the other weights rescaled. The weights are starting values, not tuned.

If the model cannot load, the app uses TF-IDF instead. Scores rank results; they are not probabilities.

## Testing
```powershell
cd backend
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe evaluate.py
```
`evaluate.py` compares TF-IDF with embeddings using Precision@3 (share of the top 3 that have a
genre in common) and reports response time.

## Limitations
- The starting list has only 15 movies, so accuracy figures are not reliable.
- Online search needs internet, is limited to 1,000 requests a day on the free OMDb key,
  and may miss regional films or give only short descriptions.
- Embeddings for every movie are recalculated after each addition, which slows down as the list grows.
- A shared genre is a rough measure of relevance.
- Details for the original 15 movies were entered without checking them against a database.
- The watchlist is local, with no user accounts.
- Runs on Flask's development server; not set up for public hosting.

## Screenshots
![Home page](docs/screenshots/home.png)
![Recommendations](docs/screenshots/recommendations.png)
![Watchlist](docs/screenshots/watchlist.png)
