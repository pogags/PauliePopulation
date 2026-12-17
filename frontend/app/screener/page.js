import { api } from "../../lib";
import CardTable from "../../components/CardTable";
export default async function Screener({ searchParams }) {
  const sp = await searchParams;
  const qs = new URLSearchParams(Object.entries(sp).filter(([, v]) => v)).toString();
  const rows = await api("/api/screener?" + qs);
  return (<><h1>Screener</h1><p className="sub">Filter cards by price, momentum and rarity.</p>
    <form className="filters">
      <label>Min price<input name="min_price" type="number" defaultValue={sp.min_price} /></label>
      <label>Max price<input name="max_price" type="number" defaultValue={sp.max_price} /></label>
      <label>Min 30d %<input name="min_change" type="number" step="0.1" defaultValue={sp.min_change} /></label>
      <label>Rarity<select name="rarity" defaultValue={sp.rarity || ""}>
        <option value="">Any</option><option>Holo Rare</option><option>Secret Rare</option><option>Special Illustration</option><option>Rare</option></select></label>
      <button>Apply</button></form>
    <p className="tag">{rows.length} results</p><CardTable rows={rows} /></>);
}
