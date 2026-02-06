const API_BASE = process.env.REACT_APP_API_BASE_URL || "http://localhost:8000";

export async function apiFetch(path, token, options = {}) {
  const headers = options.headers || {};
  if (token) headers["Authorization"] = `Bearer ${token}`;
  if (!(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!res.ok) {
    const text = await res.text();
    let msg;
    try {
      msg = JSON.parse(text).detail;
    } catch {
      msg = text;
    }
    throw new Error(msg || res.statusText);
  }

  const contentType = res.headers.get("content-type") || "";
  if (contentType.includes("application/json")) return res.json();
  return res.blob();
}