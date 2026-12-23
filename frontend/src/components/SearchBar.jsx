import { useState } from "react";
import { useNavigate } from "react-router-dom";

export default function SearchBar({ initial = "" }) {
  const [text, setText] = useState(initial);
  const navigate = useNavigate();

  function submit(event) {
    event.preventDefault();
    if (text.trim()) navigate(`/discover?q=${encodeURIComponent(text.trim())}`);
  }

  return (
    <form onSubmit={submit} className="flex w-full max-w-xl gap-2">
      <input value={text} onChange={(e) => setText(e.target.value)} maxLength={200}
        aria-label="Search movies" placeholder="Title, actor, genre or keyword"
        className="min-w-0 flex-1 rounded-lg border border-violet-800 bg-[#131634] px-4 py-3 outline-none focus:border-blue-400" />
      <button className="rounded-lg bg-blue-600 px-5 font-medium text-white hover:bg-blue-500">Search</button>
    </form>
  );
}
