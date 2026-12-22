import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "BidClarity | Scope & clarification workbench",
  description: "A synthetic Azure bid review workbench.",
};

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <a className="skip-link" href="#main">
          Skip to content
        </a>
        <header className="topbar">
          <Link className="brand" href="/opportunities">
            <span className="brand-mark" aria-hidden="true">
              b.
            </span>
            BidClarity
          </Link>
          <span className="topbar-label">SCOPE & CLARIFICATION WORKBENCH</span>
          <span className="session-label">Local workspace</span>
        </header>
        <div className="fixture-banner">
          <span className="live-dot" /> SYNTHETIC FIXTURE MODE{" "}
          <span>
            Deterministic sample results · No live AI · No private uploads
          </span>
        </div>
        <main id="main">{children}</main>
        <footer>
          Decisions grounded in evidence. Commitments approved by people.{" "}
          <span>Local fixture · v0.1</span>
        </footer>
      </body>
    </html>
  );
}
