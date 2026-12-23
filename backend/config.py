"""All settings in one place. Environment variables can override them."""
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")          # reads secrets from backend/.env
TMDB_API_KEY = os.getenv("TMDB_API_KEY", "").strip()
OMDB_API_KEY = os.getenv("OMDB_API_KEY", "").strip()
DATABASE = Path(os.getenv("WATCHLIST_DB", Path(__file__).parent / "watchlist.db"))

DATA_FILE = Path(os.getenv("MOVIES_CSV", Path(__file__).parent / "data" / "movies.csv"))
FRONTEND_ORIGINS = os.getenv("FRONTEND_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
DEFAULT_LIMIT = 10
MAX_LIMIT = 50
MAX_QUERY_LENGTH = 200
