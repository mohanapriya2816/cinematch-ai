import { useWatchlist } from "../hooks/useWatchlist.jsx";

export default function WatchlistButton({ id }) {
  const { movies, busy, toggle } = useWatchlist();
  const saved = movies.some((m) => m.id === id);
  return (
    <button onClick={() => toggle(id)} disabled={busy}
      className="rounded-lg border border-blue-500 px-3 py-2 text-sm text-blue-200 hover:bg-blue-900 disabled:opacity-50">
      {saved ? "Remove from Watchlist" : "Add to Watchlist"}
    </button>
  );
}
