import { useEffect, useState } from "react";
import { api } from "../services/api.js";

// Loads `path` and reports: data, error, loading. Pass null to load nothing.
export function useApi(path) {
  const [state, setState] = useState({ path: null, data: null, error: "" });

  useEffect(() => {
    if (!path) return;
    let cancelled = false; // ignore replies that arrive after the page changed
    api(path)
      .then((data) => !cancelled && setState({ path, data, error: "" }))
      .catch((e) => !cancelled && setState({ path, data: null, error: e.message }));
    return () => { cancelled = true; };
  }, [path]);

  const current = state.path === path;
  return {
    data: current ? state.data : null,
    error: current ? state.error : "",
    loading: Boolean(path) && !current,
  };
}
