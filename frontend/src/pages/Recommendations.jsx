import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import MovieGrid from "../components/MovieGrid.jsx";
import Poster from "../components/Poster.jsx";
import Status from "../components/Status.jsx";
import WatchlistButton from "../components/WatchlistButton.jsx";
import { useApi } from "../hooks/useApi.js";

const field = "rounded-lg border border-violet-800 bg-[#131634] px-3 py-2";

export default function Recommendations() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [text, setText] = useState("");
  const [query, setQuery] = useState("");
  const [limit, setLimit] = useState(10);
  const [genre, setGenre] = useState("");
  const [sort, setSort] = useState("score");

  const all = useApi("/movies");
  const genres = useApi("/genres");
  const path = id
    ? `/recommendations/${id}?limit=${limit}`
    : query ? `/recommendations/search?q=${encodeURIComponent(query)}&limit=${limit}` : null;
  const recs = useApi(path);

  let results = recs.data?.results ?? [];
  if (genre) results = results.filter((m) => m.genre.includes(genre));
  if (sort === "title") results = [...results].sort((a, b) => a.title.localeCompare(b.title));
  if (sort === "year") results = [...results].sort((a, b) => b.release_year.localeCompare(a.release_year));

  const movie = id ? recs.data?.movie : null;

  function describe(event) {
    event.preventDefault();
    setQuery(text.trim());
    navigate("/recommendations");
  }

  return (
    <>
      <h1 className="mb-4 text-3xl font-bold text-white">Recommendations</h1>
      <div className="flex flex-col gap-3">
        <select aria-label="Choose a movie" value={id ?? ""} className={`${field} max-w-xl`}
          onChange={(e) => { setQuery(""); setText(""); navigate(e.target.value ? `/recommendations/${e.target.value}` : "/recommendations"); }}>
          <option value="">Choose a movie…</option>
          {all.data?.movies.map((m) => <option key={m.id} value={m.id}>{m.title}</option>)}
        </select>
        <form onSubmit={describe} className="flex max-w-xl gap-2">
          <input value={text} onChange={(e) => setText(e.target.value)} maxLength={200}
            aria-label="Describe a movie" placeholder="Or describe it: space and human survival"
            className={`${field} min-w-0 flex-1`} />
          <button className="rounded-lg bg-blue-600 px-4 text-white hover:bg-blue-500">Find</button>
        </form>
      </div>

      <Status {...all} />
      <Status {...recs} />

      {movie && (
        <section className="mt-6 flex flex-col gap-5 rounded-xl bg-[#131634] p-5 sm:flex-row">
          <Poster movie={movie} className="h-52 w-full shrink-0 rounded-lg sm:w-36" />
          <div className="space-y-2">
            <h2 className="text-2xl font-semibold text-white">{movie.title} {movie.release_year && `(${movie.release_year})`}</h2>
            <p>{movie.description}</p>
            {movie.genre.length > 0 && <p><b>Genre:</b> {movie.genre.join(", ")}</p>}
            {movie.director.length > 0 && <p><b>Director:</b> {movie.director.join(", ")}</p>}
            {movie.cast.length > 0 && <p><b>Cast:</b> {movie.cast.join(", ")}</p>}
            <WatchlistButton id={movie.id} />
          </div>
        </section>
      )}

      {recs.data && (
        <>
          <div className="my-5 flex flex-wrap items-center gap-3">
            <label>Results{" "}
              <select value={limit} onChange={(e) => setLimit(Number(e.target.value))} className={field}>
                {[5, 10, 20].map((n) => <option key={n}>{n}</option>)}
              </select>
            </label>
            <label>Genre{" "}
              <select value={genre} onChange={(e) => setGenre(e.target.value)} className={field}>
                <option value="">All</option>
                {genres.data?.genres.map((g) => <option key={g}>{g}</option>)}
              </select>
            </label>
            <label>Sort by{" "}
              <select value={sort} onChange={(e) => setSort(e.target.value)} className={field}>
                <option value="score">Score</option>
                <option value="title">Title</option>
                <option value="year">Newest</option>
              </select>
            </label>
          </div>
          <MovieGrid movies={results} empty="No results match. Try another genre or description." />
          <p className="mt-4 text-sm text-slate-500">Scores compare similarity. They are not probabilities.</p>
        </>
      )}
    </>
  );
}
