// Every request to the Flask backend goes through this one file.
const BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:5000/api";

export async function api(path, { method = "GET", body } = {}) {
  let response;
  try {
    response = await fetch(BASE + path, {
      method,
      headers: body ? { "Content-Type": "application/json" } : undefined,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error("Cannot reach the backend. Is `python app.py` running?");
  }
  if (response.status === 204) return null; // success with no content
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Request failed");
  return data;
}
