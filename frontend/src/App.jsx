import { Link, NavLink, Route, Routes } from "react-router-dom";
import About from "./pages/About.jsx";
import Discover from "./pages/Discover.jsx";
import Home from "./pages/Home.jsx";
import Recommendations from "./pages/Recommendations.jsx";
import Watchlist from "./pages/Watchlist.jsx";
import { useWatchlist } from "./hooks/useWatchlist.jsx";

const links = [["/", "Home"], ["/discover", "Discover Movies"], ["/recommendations", "Recommendations"], ["/watchlist", "Watchlist"], ["/about", "About"]];

export default function App() {
  const { error } = useWatchlist();
  return (
    <div className="mx-auto max-w-6xl px-4 pb-16">
      <header className="flex flex-wrap items-center justify-between gap-3 border-b border-violet-900/50 py-4">
        <Link to="/" className="text-xl font-bold text-white">🎬 CineMatch <span className="text-violet-400">AI</span></Link>
        <nav className="flex flex-wrap gap-4 text-sm">
          {links.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === "/"}
              className={({ isActive }) => (isActive ? "text-violet-300" : "hover:text-white")}>{label}</NavLink>
          ))}
        </nav>
      </header>
      <main className="pt-6">
        {error && <p role="alert" className="mb-4 rounded-lg bg-red-950 p-3 text-red-200">Watchlist: {error}</p>}
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/discover" element={<Discover />} />
          <Route path="/recommendations" element={<Recommendations />} />
          <Route path="/recommendations/:id" element={<Recommendations />} />
          <Route path="/watchlist" element={<Watchlist />} />
          <Route path="/about" element={<About />} />
          <Route path="*" element={<p>Page not found. <Link to="/" className="underline">Go home</Link></p>} />
        </Routes>
      </main>
    </div>
  );
}
