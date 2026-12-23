import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../services/api.js";
import Poster from "./Poster.jsx";
import Status from "./Status.jsx";

export default function OnlineSearch({ query }) {
  const [results, setResults] = useState(null);
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  async function run(label, action) {
    setBusy(label);
    setError("");
    try {
      await action();
    } catch (e) {
      setError(e.message);
    }
    setBusy("");
  }

  const search = () => run("search", async () =>
    setResults((await api(`/online/search?q=${encodeURIComponent(query)}`)).results));

  const add = (imdbId) => run(imdbId, async () => {
    const data = await api("/online/add", { method: "POST", body: { imdb_id: imdbId } });
    navigate(`/recommendations/${data.movie.id}`);
  });

  return (
    <section className="mt-8 border-t border-violet-900/50 pt-5">
      <p className="mb-3">Not the movie you wanted?</p>
      <button onClick={search} disabled={Boolean(busy)}
        className="rounded-lg bg-blue-600 px-4 py-2 text-white hover:bg-blue-500 disabled:opacity-50">
        {busy === "search" ? "Searching…" : `Search online for "${query}"`}
      </button>
      <Status error={error} />
      {results && !results.length && <p className="py-4 text-slate-400">Nothing found online. Check the spelling.</p>}
      <ul className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-5">
        {results?.map((movie) => (
          <li key={movie.imdb_id} className="flex flex-col gap-2 rounded-xl bg-[#131634] p-3">
            <Poster movie={movie} className="aspect-[2/3] w-full rounded-lg" />
            <p className="font-medium text-white">{movie.title} {movie.year && `(${movie.year})`}</p>
            <button onClick={() => add(movie.imdb_id)} disabled={Boolean(busy)}
              className="mt-auto rounded-lg bg-violet-600 px-3 py-2 text-sm text-white hover:bg-violet-500 disabled:opacity-50">
              {busy === movie.imdb_id ? "Adding…" : "Add"}
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
