import { Link } from "react-router-dom";
import Poster from "./Poster.jsx";
import WatchlistButton from "./WatchlistButton.jsx";

export default function MovieCard({ movie }) {
  return (
    <article className="flex flex-col overflow-hidden rounded-xl border border-violet-900/50 bg-[#131634] transition hover:-translate-y-1 hover:border-violet-500">
      <Poster movie={movie} className="h-36 w-full" />
      <div className="flex flex-1 flex-col gap-2 p-4">
        <h3 className="font-semibold text-white">{movie.title}</h3>
        <p className="text-sm text-slate-400">
          {[movie.release_year, movie.genre.join(", ")].filter(Boolean).join(" · ")}
        </p>
        {movie.score !== undefined && (
          <p className="text-sm text-blue-300">Similarity score: {movie.score.toFixed(3)}</p>
        )}
        {movie.reasons && (
          <ul className="list-inside list-disc text-xs text-slate-400">
            {movie.reasons.map((reason) => <li key={reason}>{reason}</li>)}
          </ul>
        )}
        <Link to={`/recommendations/${movie.id}`}
          className="mt-auto rounded-lg bg-violet-600 px-3 py-2 text-center text-sm font-medium text-white hover:bg-violet-500">
          View Details
        </Link>
        <WatchlistButton id={movie.id} />
      </div>
    </article>
  );
}
