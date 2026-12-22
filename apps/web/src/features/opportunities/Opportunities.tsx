"use client";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useRef, useState } from "react";
import { Badge } from "@/components/ui/Badge";
import { type Opportunity, request } from "@/lib/api/client";

export function Opportunities() {
  const router = useRouter();
  const [items, setItems] = useState<Opportunity[]>([]);
  const [name, setName] = useState("Harbor platform & AI");
  const [deadline, setDeadline] = useState("2027-01-15T17:00");
  const [timezone, setTimezone] = useState("Asia/Kolkata");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const requestKey = useRef("");
  useEffect(() => {
    request<Opportunity[]>("/opportunities")
      .then(setItems)
      .catch((e) => setError(e.message));
  }, []);
  return (
    <div className="page">
      <div className="eyebrow">YOUR BID WORKSPACE</div>
      <h1>Clarity before commitment.</h1>
      <p className="lead">
        Turn a bid pack into evidence-backed questions and accountable scope
        decisions.
      </p>
      {error && (
        <p role="alert" className="alert">
          {error}
        </p>
      )}
      <div className="landing-grid">
        <section className="card sample-card">
          <Badge tone="green">01 / GUIDED SAMPLE</Badge>
          <h2>Harbor platform & AI</h2>
          <p>
            A synthetic Azure platform bid with an AI assistant, a network
            annexure and unresolved recovery targets.
          </p>
          <div className="sample-facts">
            <span>2 source documents</span>
            <span>4 review rules</span>
            <span>3 material findings</span>
          </div>
          <ol className="journey">
            <li>Inspect sources and findings</li>
            <li>Approve and issue a register</li>
            <li>Record an answer and review its impact</li>
          </ol>
          <form
            onSubmit={async (e) => {
              e.preventDefault();
              setBusy(true);
              setError("");
              try {
                if (!requestKey.current)
                  requestKey.current = crypto.randomUUID();
                const obj = await request<Opportunity>(
                  "/opportunities",
                  "POST",
                  {
                    idempotency_key: requestKey.current,
                    name,
                    sample_id: "harbor",
                    stage: "bid",
                    deadline: `${deadline}${timezone === "UTC" ? "Z" : "+05:30"}`,
                    timezone,
                  },
                );
                router.push(`/opportunities/${obj.id}/scope-review`);
              } catch (e) {
                setError((e as Error).message);
                setBusy(false);
              }
            }}
          >
            <label htmlFor="name">
              Opportunity name <span>Synthetic aliases only</span>
            </label>
            <input
              id="name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
              maxLength={120}
            />
            <div className="form-row">
              <div>
                <label htmlFor="deadline">Clarification deadline</label>
                <input
                  id="deadline"
                  type="datetime-local"
                  value={deadline}
                  onChange={(e) => setDeadline(e.target.value)}
                  required
                />
              </div>
              <div>
                <label htmlFor="timezone">Time zone</label>
                <select
                  id="timezone"
                  value={timezone}
                  onChange={(e) => setTimezone(e.target.value)}
                >
                  <option>Asia/Kolkata</option>
                  <option>UTC</option>
                </select>
              </div>
            </div>
            <button type="submit" disabled={busy}>
              {busy ? "Creating workspace…" : "Start synthetic review →"}
            </button>
          </form>
        </section>
        <section className="workspace-list">
          <h2>
            Recent opportunities <span className="count">{items.length}</span>
          </h2>
          {items.length === 0 ? (
            <div className="empty">
              <span className="empty-icon" aria-hidden="true">
                ↗
              </span>
              <h3>Your next bid starts here</h3>
              <p>
                Start the sample to explore the complete review workflow. This
                browser tab has its own expiring session.
              </p>
            </div>
          ) : (
            items.map((item) => (
              <Link
                className="opportunity-link"
                href={`/opportunities/${item.id}/scope-review`}
                key={item.id}
              >
                <Badge>FIXTURE</Badge>
                <h3>{item.name}</h3>
                <p>
                  {item.clarifications.length} questions · {item.issues.length}{" "}
                  issued registers
                </p>
                <span>Open workspace →</span>
              </Link>
            ))
          )}
          <aside className="note">
            <h3>Know what this demo proves</h3>
            <p>
              Workflow, source anchors and review controls. Fixture results do
              not establish live AI quality or validated Azure coverage.
            </p>
          </aside>
        </section>
      </div>
    </div>
  );
}
