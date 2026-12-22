"use client";
import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { Badge } from "@/components/ui/Badge";
import { type Job, type Opportunity, request } from "@/lib/api/client";
import { AnswerPanel } from "./AnswerPanel";
import { ExportPanel } from "./ExportPanel";
import { ReviewPanel } from "./ReviewPanel";
import { SourcePanel } from "./SourcePanel";

const tabs = [
  ["overview", "Overview"],
  ["bid-pack", "Bid pack"],
  ["scope-review", "Scope review"],
  ["clarifications", "Clarifications"],
  ["answers", "Answers & decisions"],
];

export function Workspace({ id, view }: { id: string; view: string }) {
  const [obj, setObj] = useState<Opportunity>();
  const [job, setJob] = useState<Job>();
  const [guidanceJob, setGuidanceJob] = useState<Job>();
  const [selected, setSelected] = useState("");
  const [filter, setFilter] = useState("all");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const refresh = useCallback(async () => {
    const result = await request<Opportunity>(`/opportunities/${id}`);
    setObj(result);
    if (result.job_id)
      setJob(await request<Job>(`/opportunities/${id}/jobs/${result.job_id}`));
    if (result.guidance_job_id)
      setGuidanceJob(
        await request<Job>(
          `/opportunities/${id}/jobs/${result.guidance_job_id}`,
        ),
      );
  }, [id]);
  useEffect(() => {
    refresh().catch((e) => setError(e.message));
  }, [refresh]);
  useEffect(() => {
    if (
      (job && ["queued", "running"].includes(job.state)) ||
      (guidanceJob && ["queued", "running"].includes(guidanceJob.state))
    ) {
      const timer = setInterval(() => {
        refresh().catch((e) => setError(e.message));
      }, 700);
      return () => clearInterval(timer);
    }
  }, [job, guidanceJob, refresh]);
  async function requestGuidanceRefresh(findingId: string) {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      const queued = await request<Job>(
        `/opportunities/${id}/guidance/${findingId}/refresh`,
        "POST",
        {
          expected_revision: obj?.revision,
          idempotency_key: crypto.randomUUID(),
        },
      );
      setGuidanceJob(queued);
      await refresh();
      setMessage(
        "Public Learn refresh queued. Only the fixed generic topic is sent.",
      );
    } catch (e) {
      setError((e as Error).message);
      await refresh().catch(() => undefined);
    } finally {
      setBusy(false);
    }
  }
  async function mutate(path: string, method: string, body: unknown) {
    setBusy(true);
    setError("");
    setMessage("");
    try {
      setObj(
        await request<Opportunity>(`/opportunities/${id}${path}`, method, body),
      );
      setMessage("Saved. The workspace reflects the current revision.");
    } catch (e) {
      setError((e as Error).message);
      await refresh().catch(() => undefined);
    } finally {
      setBusy(false);
    }
  }
  if (!obj)
    return (
      <div className="page">
        <h1>Opening workspace</h1>
        <p role={error ? "alert" : "status"}>
          {error || "Loading the synthetic opportunity…"}
        </p>
        <Link href="/opportunities">Back to opportunities</Link>
      </div>
    );
  const visible = obj.clarifications.filter(
    (q) =>
      filter === "all" || q.freshness === filter || q.review_state === filter,
  );
  const item = visible.find((q) => q.id === selected) || visible[0];
  const active = job && ["queued", "running"].includes(job.state);
  return (
    <div className="page workspace">
      <Link className="back" href="/opportunities">
        ← Opportunities
      </Link>
      <div className="workspace-heading">
        <div>
          <div className="eyebrow">BID-STAGE REVIEW · SYNTHETIC SAMPLE</div>
          <h1>{obj.name}</h1>
          <p className="hint">
            Clarifications due {obj.deadline.replace("T", " ")} · {obj.timezone}
          </p>
        </div>
        <Badge tone="green">
          {
            obj.clarifications.filter(
              (q) => q.review_state === "approved" && q.freshness === "current",
            ).length
          }{" "}
          approved / {obj.clarifications.length} questions
        </Badge>
      </div>
      <nav className="tabs" aria-label="Opportunity workspaces">
        {tabs.map(([slug, title]) => (
          <Link
            key={slug}
            href={`/opportunities/${id}${slug === "overview" ? "" : `/${slug}`}`}
            aria-current={view === slug ? "page" : undefined}
          >
            {title}
          </Link>
        ))}
      </nav>
      {error && (
        <p role="alert" className="alert">
          {error}
        </p>
      )}
      {message && (
        <p role="status" className="success">
          {message}
        </p>
      )}
      {job && (
        <div className="job-strip" role="status">
          <strong>
            {active
              ? "Processing sample"
              : job.state === "completed"
                ? "Sample ready for review"
                : `Analysis ${job.state}`}
          </strong>
          <span>
            {job.completed_stages.length} stages completed · {job.stage} ·{" "}
            {job.provider_calls} provider calls
          </span>
          {job.error && <span>{job.error}</span>}
          {active && (
            <button
              type="button"
              className="quiet"
              onClick={async () => {
                try {
                  setJob(
                    await request<Job>(
                      `/opportunities/${id}/jobs/${job.id}/cancel`,
                      "POST",
                    ),
                  );
                } catch (e) {
                  setError((e as Error).message);
                }
              }}
            >
              Cancel
            </button>
          )}
        </div>
      )}
      {view === "overview" && (
        <section className="overview-grid">
          <div className="card">
            <h2>Work that needs a decision</h2>
            <p>{obj.scope}</p>
            <ul>
              <li>
                {
                  obj.clarifications.filter(
                    (q) => q.review_state !== "approved",
                  ).length
                }{" "}
                questions await review
              </li>
              <li>
                {obj.decisions.filter((d) => d.freshness === "stale").length}{" "}
                scope decisions need reassessment
              </li>
              <li>{obj.issues.length} immutable registers issued</li>
            </ul>
            <Link
              className="text-link"
              href={`/opportunities/${id}/scope-review`}
            >
              Review the evidence →
            </Link>
          </div>
          <div className="card">
            <h2>Processing boundary</h2>
            <p>
              {obj.policy}. Sample parsing and analysis use fixtures. An
              explicit public Learn refresh sends only a fixed generic Azure
              topic.
            </p>
            <p>
              Live semantic quality, private authentication and broad Azure
              coverage are not verified.
            </p>
            <h3>Opportunity team</h3>
            <p>{Object.values(obj.team_map).join(" · ")}</p>
          </div>
        </section>
      )}
      {view === "bid-pack" && (
        <section className="card">
          <div className="section-top">
            <h2>Document inventory</h2>
            <Badge>Uploads disabled</Badge>
          </div>
          <p>
            Original synthetic content and SHA-256 hashes are retained. This
            slice supports the included Markdown grammar; PDF/DOCX/XLSX and OCR
            are not enabled.
          </p>
          {obj.documents.map((doc) => (
            <details key={doc.id} className="document">
              <summary>
                {doc.name} · v{doc.version} · {doc.extraction_status}
              </summary>
              <p>{doc.authority}</p>
              <code className="hash">{doc.content_hash}</code>
              <pre>{doc.content}</pre>
            </details>
          ))}
          <h3>Reconciliation</h3>
          <p>
            The annexure supplements NET-01. The sample addendum explicitly
            changes DR-01 only.
          </p>
          <button
            type="button"
            className="secondary"
            disabled={
              busy ||
              job?.state !== "completed" ||
              obj.documents.some((d) => d.id === "amendment.md")
            }
            onClick={() =>
              void mutate("/sample-amendment", "POST", {
                expected_revision: obj.revision,
              })
            }
          >
            Apply synthetic DR addendum
          </button>
        </section>
      )}
      {["scope-review", "clarifications", "answers"].includes(view) && (
        <>
          <div className="review-grid">
            <aside className="finding-list" aria-label="Findings">
              <div className="section-top">
                <h2>Review queue</h2>
                <span className="count">{visible.length}</span>
              </div>
              <label htmlFor="filter" className="sr-only">
                Filter findings
              </label>
              <select
                id="filter"
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
              >
                <option value="all">All findings</option>
                <option value="approved">Approved</option>
                <option value="stale">Stale</option>
                <option value="in-review">Awaiting review</option>
              </select>
              {visible.map((q) => (
                <button
                  type="button"
                  key={q.id}
                  className={`finding ${item?.id === q.id ? "selected" : ""}`}
                  aria-pressed={item?.id === q.id}
                  onClick={() => {
                    setSelected(q.id);
                    setMessage("");
                  }}
                >
                  <span>
                    {q.id}{" "}
                    <span className="finding-status">
                      {q.freshness === "stale"
                        ? "STALE"
                        : q.review_state.toUpperCase()}
                    </span>
                  </span>
                  <strong>
                    {
                      obj.findings.find((f) => q.finding_ids.includes(f.id))
                        ?.title
                    }
                  </strong>
                  <small>{q.owner}</small>
                </button>
              ))}
              <div className="suppressed">
                <h3>Already answered</h3>
                {obj.suppressed.map((text) => (
                  <p key={text}>{text}</p>
                ))}
                <p className="hint">Design-only colour choices deferred.</p>
              </div>
            </aside>
            {item ? (
              <>
                {view === "answers" ? (
                  <AnswerPanel
                    key={`${item.id}-${item.revision}`}
                    obj={obj}
                    item={item}
                    busy={busy}
                    ready={job?.state === "completed"}
                    mutate={mutate}
                  />
                ) : (
                  <ReviewPanel
                    key={`${item.id}-${item.revision}`}
                    obj={obj}
                    item={item}
                    busy={busy}
                    ready={job?.state === "completed"}
                    mutate={mutate}
                  />
                )}
                <SourcePanel
                  key={item.id}
                  obj={obj}
                  item={item}
                  job={guidanceJob}
                  busy={busy}
                  ready={job?.state === "completed"}
                  requestRefresh={requestGuidanceRefresh}
                  reviewCandidate={(candidateId, accept, note) =>
                    mutate(`/guidance/${candidateId}/review`, "POST", {
                      expected_revision: obj.revision,
                      accept,
                      note,
                    })
                  }
                  cancelRefresh={async () => {
                    if (!guidanceJob) return;
                    try {
                      setGuidanceJob(
                        await request<Job>(
                          `/opportunities/${id}/jobs/${guidanceJob.id}/cancel`,
                          "POST",
                        ),
                      );
                    } catch (e) {
                      setError((e as Error).message);
                    }
                  }}
                />
              </>
            ) : (
              <div className="card empty">
                <h2>
                  {active ? "Preparing evidence…" : "No findings in this view"}
                </h2>
                <p>
                  {active
                    ? "Stages are saved by the background worker. This page resumes after reload."
                    : "Change the filter or inspect the processing state above."}
                </p>
              </div>
            )}
          </div>
          {view === "clarifications" && (
            <ExportPanel
              obj={obj}
              ready={job?.state === "completed"}
              refresh={refresh}
              report={setError}
            />
          )}
        </>
      )}
    </div>
  );
}
