const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";
export const session = {
  get token() { return localStorage.getItem("token"); },
  set(t) { t ? localStorage.setItem("token", t) : localStorage.removeItem("token"); },
};
export async function api(path, method = "GET", body) {
  const res = await fetch(BASE + path, { method, headers: { "Content-Type": "application/json", ...(session.token ? { Authorization: "Bearer " + session.token } : {}) },
    body: body ? JSON.stringify(body) : undefined });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail || "Request failed"));
  return data;
}
