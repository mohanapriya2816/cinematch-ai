export default function Poster({ movie, className = "" }) {
  if (movie.poster_url)
    return <img src={movie.poster_url} alt={`${movie.title} poster`} className={`object-cover ${className}`} />;
  return (
    <div aria-hidden="true" className={`flex items-center justify-center bg-gradient-to-br from-violet-900 to-blue-950 ${className}`}>
      <span className="text-5xl font-bold text-white/40">{movie.title[0]}</span>
    </div>
  );
}
