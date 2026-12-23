import Status from "../components/Status.jsx";
import { useApi } from "../hooks/useApi.js";

export default function About() {
  const health = useApi("/health");
  return (
    <div className="max-w-2xl space-y-4">
      <h1 className="text-3xl font-bold text-white">About CineMatch AI</h1>
      <p>CineMatch AI recommends movies by comparing descriptions (TF-IDF and sentence embeddings), genres, cast and directors.</p>
      <p className="text-sm text-slate-400">This product uses the TMDB API but is not endorsed or certified by TMDB.</p>
      <Status {...health} />
      {health.data && (
        <p>{health.data.movies} movies loaded. Meaning-based search is {health.data.semantic ? "on" : "off (using word matching)"}.</p>
      )}
    </div>
  );
}
