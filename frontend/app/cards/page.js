import { api } from "../../lib";
import CardTable from "../../components/CardTable";
export default async function Cards({ searchParams }) {
  const { q = "" } = await searchParams;
  const rows = await api("/api/cards?q=" + encodeURIComponent(q));
  return (<><h1>Cards</h1><p className="sub">Search singles by name.</p>
    <form className="filters"><label>Name<input name="q" defaultValue={q} placeholder="Charizard" /></label><button>Search</button></form>
    <CardTable rows={rows} /></>);
}
