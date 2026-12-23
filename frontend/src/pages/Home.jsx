import MovieGrid from "../components/MovieGrid.jsx";
import SearchBar from "../components/SearchBar.jsx";
import Status from "../components/Status.jsx";
import { useApi } from "../hooks/useApi.js";

export default function Home() {
  const all = useApi("/movies");
  const featured = all.data?.movies.slice(0, 4) ?? [];
  const seed = all.data?.movies.find((m) => m.title === "Interstellar") ?? all.data?.movies[0];
  const recs = useApi(seed ? `/recommendations/${seed.id}?limit=4` : null);

  return (
    <>
      <section className="flex flex-col items-center gap-6 py-14 text-center">
        <h1 className="text-4xl font-bold text-white sm:text-5xl">Discover Your Next Favourite Movie</h1>
        <SearchBar />
      </section>
      <Status {...all} />
      {all.data && (
        <>
          <h2 className="mb-4 text-2xl font-semibold text-white">Featured movies</h2>
          <MovieGrid movies={featured} />
        </>
      )}
      <Status {...recs} />
      {recs.data && (
        <>
          <h2 className="mt-10 mb-4 text-2xl font-semibold text-white">Recommended if you like {seed.title}</h2>
          <MovieGrid movies={recs.data.results} />
        </>
      )}
    </>
  );
}
