export const API = process.env.API_URL || "http://localhost:8000";
export async function api(path) {
  const r = await fetch(API + path, { cache: "no-store" });
  if (!r.ok) throw new Error(`API ${path}: ${r.status}`);
  return r.json();
}
export const usd = (n) => n == null ? "–" : n.toLocaleString("en-US", { style: "currency", currency: "USD", maximumFractionDigits: n >= 1000 ? 0 : 2 });
export const int = (n) => n == null ? "–" : n.toLocaleString("en-US");
export const tcg = (id) => `https://www.tcgplayer.com/product/${id}`;
