import MovieCard from "./MovieCard.jsx";

export default function MovieGrid({ movies, empty = "No movies found." }) {
  if (!movies.length) return <p className="py-6 text-slate-400">{empty}</p>;
  return (
    <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
      {movies.map((movie) => <MovieCard key={movie.id} movie={movie} />)}
    </div>
  );
}
