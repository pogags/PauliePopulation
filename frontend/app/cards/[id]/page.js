import { api, usd, int, tcg } from "../../../lib";
import Score from "../../../components/Score";
export default async function Card({ params, searchParams }) {
  const { id } = await params;
  const { model = "main" } = await searchParams;
  const c = await api(`/api/cards/${id}?model_name=${model}`);
  return (<>
    <h1>{c.card}</h1><p className="sub">{c.set} · <a href={tcg(id)} target="_blank" rel="noreferrer">TCGplayer</a></p>
    <div className="grid g2">{c.grades.map((g) => (
      <div className="panel" key={g.grade}>
        <h2>{g.grade}</h2>
        <div className="big">{usd(g.price_usd)} <Score v={g.underrated_score} flag={g.flag} /></div>
        <p className="mute">Model expects {usd(g.predicted_usd)}. {g.flag === "underrated" ? "Flagged underrated." : g.flag ? "Flagged, but check the data." : "Not flagged."}</p>
        {g.data_check.length > 0 && <ul className="warnlist">{g.data_check.map((n) => <li key={n}>{n}</li>)}</ul>}
        <table><tbody>
          <tr><td className="mute">PSA 10 / 9 / 8 pop</td><td className="num">{int(g.pop_psa10)} / {int(g.pop_psa9)} / {int(g.pop_psa8)}</td></tr>
          <tr><td className="mute">Total graded</td><td className="num">{int(g.graded_total)}</td></tr>
          <tr><td className="mute">Gem rate</td><td className="num">{g.gem_rate_pct}%</td></tr>
          <tr><td className="mute">10-to-9 ratio</td><td className="num">{g.ratio_10_to_9}</td></tr>
          <tr><td className="mute">Recent sales</td><td className="num">{int(g.sales)}</td></tr>
          <tr><td className="mute">Era / type</td><td className="num">{g.era} / {g.card_type}</td></tr>
          <tr><td className="mute">In model fit</td><td className="num">{g.in_fit ? "yes" : "no"}</td></tr>
        </tbody></table>
        <h2 style={{ marginTop: 14 }}>What moves the expected price</h2>
        <table><tbody>{Object.entries(g.drivers).map(([k, v]) => (
          <tr key={k}><td className="mute">{k}</td><td className={"num " + (v >= 0 ? "up" : "down")}>{v >= 0 ? "+" : ""}{v}%</td></tr>))}</tbody></table>
      </div>))}</div>
  </>);
}
