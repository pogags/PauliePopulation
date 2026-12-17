import { api } from "../../lib";
import CardTable from "../../components/CardTable";
export default async function Sealed() {
  const rows = await api("/api/sealed");
  return (<><h1>Sealed product</h1><p className="sub">Booster boxes, ETBs and more.</p><CardTable rows={rows} base="" /></>);
}
