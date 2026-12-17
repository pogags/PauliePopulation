import Link from "next/link";
import Spark from "./Spark";
import Change from "./Change";
import { usd } from "../lib";
export default function CardTable({ rows, base = "/cards" }) {
  return (
    <div className="panel"><table>
      <thead><tr><th>Name</th><th>Set</th><th className="num">Price</th><th className="num">30d</th><th className="num">Trend</th></tr></thead>
      <tbody>{rows.map((c) => (
        <tr key={c.id}>
          <td>{base ? <Link href={`${base}/${c.id}`}>{c.name}</Link> : c.name}</td>
          <td className="mute">{c.set}</td>
          <td className="num">{usd(c.price)}</td>
          <td className="num"><Change v={c.change_30d} /></td>
          <td className="num"><Spark data={c.history} /></td>
        </tr>))}
      </tbody></table></div>
  );
}
