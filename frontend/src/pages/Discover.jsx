import { useSearchParams } from "react-router-dom";
import MovieGrid from "../components/MovieGrid.jsx";
import OnlineSearch from "../components/OnlineSearch.jsx";
import SearchBar from "../components/SearchBar.jsx";
import Status from "../components/Status.jsx";
import { useApi } from "../hooks/useApi.js";

export default function Discover() {
  const [params, setParams] = useSearchParams();
  const q = params.get("q") ?? "";
  const genre = params.get("genre") ?? "";

  const genres = useApi("/genres");
  const list = useApi(q ? `/movies/search?q=${encodeURIComponent(q)}` : "/movies");

  let movies = (q ? list.data?.results : list.data?.movies) ?? [];
  if (genre) movies = movies.filter((m) => m.genre.includes(genre));

  function chooseGenre(value) {
    const next = new URLSearchParams(params);
    value ? next.set("genre", value) : next.delete("genre");
    setParams(next);
  }

  return (
    <>
      <h1 className="mb-4 text-3xl font-bold text-white">Discover Movies</h1>
      <SearchBar key={q} initial={q} />
      <div className="my-5 flex flex-wrap gap-2">
        {["", ...(genres.data?.genres ?? [])].map((name) => (
          <button key={name || "all"} onClick={() => chooseGenre(name)} aria-pressed={genre === name}
            className={`rounded-full border px-3 py-1 text-sm ${genre === name ? "border-violet-400 bg-violet-600 text-white" : "border-violet-900 hover:border-violet-500"}`}>
            {name || "All"}
          </button>
        ))}
      </div>
      <Status {...list} />
      {list.data && <MovieGrid movies={movies} />}
      {list.data?.suggestions?.length > 0 && (
        <p>Did you mean:{" "}
          {list.data.suggestions.map((title) => (
            <button key={title} onClick={() => setParams({ q: title })} className="mr-3 text-blue-300 underline">{title}</button>
          ))}
        </p>
      )}
      {q && list.data && <OnlineSearch key={`online-${q}`} query={q} />}
    </>
  );
}
