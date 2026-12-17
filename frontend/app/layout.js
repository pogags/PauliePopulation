import "./globals.css";
import Link from "next/link";
export const metadata = { title: "Pokemon Market" };
const links = [["market", "Market"], ["cards", "Cards"], ["sealed", "Sealed"], ["screener", "Screener"], ["portfolio", "Portfolio"]];
export default function Layout({ children }) {
  return (
    <html lang="en"><body>
      <nav><Link href="/market" className="brand">PokeMarket</Link>
        {links.map(([h, l]) => <Link key={h} href={"/" + h}>{l}</Link>)}</nav>
      <main>{children}</main>
    </body></html>
  );
}
