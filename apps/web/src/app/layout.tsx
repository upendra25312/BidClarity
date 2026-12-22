import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";

export const metadata: Metadata = {
  title: "BidClarity | Scope & clarification workbench",
  description: "A local bid document and clarification workbench.",
};

export default function Layout({ children }: { children: React.ReactNode }) {
  const privateMode = process.env.NEXT_PUBLIC_BC_WEB_MODE === "local_private";
  return (
    <html lang="en">
      <body>
        <a className="skip-link" href="#main">
          Skip to content
        </a>
        <header className="topbar">
          <Link
            className="brand"
            href={privateMode ? "/private" : "/opportunities"}
          >
            <span className="brand-mark" aria-hidden="true">
              b.
            </span>
            BidClarity
          </Link>
          <span className="topbar-label">SCOPE & CLARIFICATION WORKBENCH</span>
          <span className="session-label">Local workspace</span>
        </header>
        <div className="fixture-banner">
          <span className="live-dot" />{" "}
          {privateMode ? "LOCAL PRIVATE INTAKE" : "SYNTHETIC FIXTURE MODE"}{" "}
          <span>
            {privateMode
              ? "Authenticated team access · No model calls · Manual review required"
              : "Deterministic sample results · No live AI · No private uploads"}
          </span>
        </div>
        <main id="main">{children}</main>
        <footer>
          Decisions grounded in evidence. Commitments approved by people.{" "}
          <span>
            {privateMode
              ? "Local private intake · v0.1"
              : "Local fixture · v0.1"}
          </span>
        </footer>
      </body>
    </html>
  );
}
