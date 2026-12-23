export default function Status({ loading, error }) {
  if (loading) return <p className="py-6 text-slate-400">Loading…</p>;
  if (error) return <p role="alert" className="my-4 rounded-lg bg-red-950 p-4 text-red-200">{error}</p>;
  return null;
}
