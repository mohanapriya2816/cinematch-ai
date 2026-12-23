import { Link } from "react-router-dom";
import MovieGrid from "../components/MovieGrid.jsx";
import Status from "../components/Status.jsx";
import { useWatchlist } from "../hooks/useWatchlist.jsx";

export default function Watchlist() {
  const { movies, loading, error } = useWatchlist();
  return (
    <>
      <h1 className="text-3xl font-bold text-white">Watchlist</h1>
      <p className="mt-2 mb-5 text-sm text-slate-400">
        Saved on this computer's copy of the app. It is not a personal cloud account.
      </p>
      <Status loading={loading} />
      {!loading && !error && <MovieGrid movies={movies} empty="Your watchlist is empty." />}
      {!loading && !movies.length && <Link to="/discover" className="text-blue-300 underline">Find movies</Link>}
    </>
  );
}
