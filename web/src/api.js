// All model calls go through the Netlify Function; the API key never reaches the browser.
const ACCESS_KEY = "experts21.accessCode";

export function getAccessCode() {
  try { return localStorage.getItem(ACCESS_KEY) || ""; } catch { return ""; }
}
export function setAccessCode(v) {
  try { v ? localStorage.setItem(ACCESS_KEY, v) : localStorage.removeItem(ACCESS_KEY); } catch { /* storage unavailable */ }
}

export async function ask(body) {
  const headers = { "content-type": "application/json" };
  const code = getAccessCode();
  if (code) headers["x-access-code"] = code;
  const res = await fetch("/api/ask", { method: "POST", headers, body: JSON.stringify(body) });
  let data = {};
  try { data = await res.json(); } catch { /* non-JSON error page */ }
  if (!res.ok) {
    const msg = data.error || (res.status === 429 ? "Rate limit reached. Wait a minute." : `Request failed (${res.status})`);
    throw new Error(msg);
  }
  return data;
}
