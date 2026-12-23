// One shared watchlist, so every button knows whether a movie is already saved.
import { createContext, useContext, useEffect, useState } from "react";
import { api } from "../services/api.js";

const WatchlistContext = createContext(null);

export function WatchlistProvider({ children }) {
  const [movies, setMovies] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);

  async function refresh() {
    try {
      setMovies((await api("/watchlist")).movies);
      setError("");
    } catch (e) {
      setError(e.message);
    }
    setLoading(false);
  }

  useEffect(() => { refresh(); }, []);

  async function toggle(id) {
    setBusy(true);
    try {
      if (movies.some((m) => m.id === id)) await api(`/watchlist/${id}`, { method: "DELETE" });
      else await api("/watchlist", { method: "POST", body: { movie_id: id } });
      await refresh();
    } catch (e) {
      setError(e.message);
    }
    setBusy(false);
  }

  return (
    <WatchlistContext.Provider value={{ movies, error, loading, busy, toggle }}>
      {children}
    </WatchlistContext.Provider>
  );
}

export const useWatchlist = () => useContext(WatchlistContext);
