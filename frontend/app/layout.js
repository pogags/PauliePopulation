import "./globals.css";
import Link from "next/link";
export const metadata = { title: "PSA Pop Analysis" };
const links = [["screener", "Screener"], ["charizard", "Charizard"], ["top50", "Top 50"], ["model", "Model"]];
export default function Layout({ children }) {
  return (
    <html lang="en"><body>
      <nav><Link href="/screener" className="brand">PSA Pop Analysis</Link>
        {links.map(([h, l]) => <Link key={h} href={"/" + h}>{l}</Link>)}</nav>
      <main>{children}</main>
    </body></html>
  );
}
