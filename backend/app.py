"""CineMatch AI REST API.  Run:  python app.py"""
import re

from flask import Flask, jsonify, request
from flask_cors import CORS
from werkzeug.exceptions import HTTPException

import config
from models.recommendation_engine import RecommendationEngine
from services.movie_service import MovieService
from services.online_service import OnlineError, OnlineService
from services.search_service import SearchService
from services.tmdb_service import PosterService
from services.watchlist_service import WatchlistService


class BadRequest(ValueError):
    pass


def read_limit():
    raw = request.args.get("limit", str(config.DEFAULT_LIMIT))
    if not (raw.isascii() and raw.isdigit() and 1 <= int(raw) <= config.MAX_LIMIT):
        raise BadRequest(f"limit must be a number from 1 to {config.MAX_LIMIT}")
    return int(raw)


def read_query():
    query = request.args.get("q", "").strip()
    if not query:
        raise BadRequest("q is required")
    if len(query) > config.MAX_QUERY_LENGTH:
        raise BadRequest("q is too long")
    return query


def create_app(engine=None, database=None, posters=None, omdb_key=None):
    app = Flask(__name__)
    CORS(app, origins=config.FRONTEND_ORIGINS)

    engine = engine or RecommendationEngine(config.DATA_FILE)   # loaded once, at start-up
    movies = MovieService(engine, posters or PosterService(config.TMDB_API_KEY, config.OMDB_API_KEY))
    watchlist = WatchlistService(database or config.DATABASE, engine)
    search = SearchService(movies)
    online = OnlineService(engine, config.OMDB_API_KEY if omdb_key is None else omdb_key)

    def with_details(results):
        return [{**movies.get(r["id"]), "score": r["score"], "reasons": r["reasons"]}
                for r in results]

    @app.get("/api/health")
    def health():
        return jsonify(status="ok", movies=len(engine.movies),
                       semantic=engine.model is not None)

    @app.get("/api/movies")
    def list_movies():
        return jsonify(movies=movies.all(request.args.get("genre", "").strip()))

    @app.get("/api/movies/search")
    def search_movies():
        query = read_query()
        results = search.search(query)
        return jsonify(results=results, suggestions=[] if results else search.suggest(query))

    @app.get("/api/movies/<int:movie_id>")
    def movie_details(movie_id):
        movie = movies.get(movie_id)
        if movie is None:
            return jsonify(error="Movie not found"), 404
        return jsonify(movie)

    @app.get("/api/recommendations/<int:movie_id>")
    def recommendations(movie_id):
        limit = read_limit()
        movie = movies.get(movie_id)
        if movie is None:
            return jsonify(error="Movie not found"), 404
        return jsonify(movie=movie, results=with_details(engine.recommend(movie_id, limit)))

    @app.get("/api/recommendations/search")
    def semantic_search():
        query, limit = read_query(), read_limit()
        return jsonify(semantic=engine.model is not None,
                       results=with_details(engine.search(query, limit)))

    @app.get("/api/genres")
    def genres():
        return jsonify(genres=movies.genres())

    @app.get("/api/watchlist")
    def get_watchlist():
        return jsonify(movies=[movies.get(i) for i in watchlist.ids()])

    @app.post("/api/watchlist")
    def add_to_watchlist():
        body = request.get_json(silent=True)
        movie_id = body.get("movie_id") if isinstance(body, dict) else None
        if type(movie_id) is not int:
            raise BadRequest('send JSON like {"movie_id": 3}')
        movie = movies.get(movie_id)
        if movie is None:
            return jsonify(error="Movie not found"), 404
        if not watchlist.add(movie_id, movie["title"]):
            return jsonify(error="Already in your watchlist"), 409
        return jsonify(movie=movie), 201

    @app.delete("/api/watchlist/<int:movie_id>")
    def remove_from_watchlist(movie_id):
        movie = movies.get(movie_id)
        if movie is None or not watchlist.remove(movie["title"]):
            return jsonify(error="Not in your watchlist"), 404
        return "", 204

    @app.get("/api/online/search")
    def online_search():
        return jsonify(results=online.search(read_query()))

    @app.post("/api/online/add")
    def online_add():
        body = request.get_json(silent=True)
        imdb_id = body.get("imdb_id") if isinstance(body, dict) else None
        if not (isinstance(imdb_id, str) and re.fullmatch(r"tt[0-9]{5,10}", imdb_id)):
            raise BadRequest('send JSON like {"imdb_id": "tt0816692"}')
        movie_id, added = online.add(imdb_id)
        return jsonify(movie=movies.get(movie_id), added=added), 201 if added else 200

    @app.errorhandler(OnlineError)
    def online_failed(error):
        return jsonify(error=str(error)), error.status

    @app.errorhandler(BadRequest)
    def bad_request(error):
        return jsonify(error=str(error)), 400

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify(error=error.description), error.code

    return app


if __name__ == "__main__":
    create_app().run(port=5000)
