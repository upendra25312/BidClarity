"use client";
import { useState } from "react";
import type { Clarification, Job, Opportunity } from "@/lib/api/client";

export function SourcePanel({
  obj,
  item,
  job,
  busy,
  ready,
  requestRefresh,
  reviewCandidate,
  cancelRefresh,
}: {
  obj: Opportunity;
  item: Clarification;
  job?: Job;
  busy: boolean;
  ready: boolean;
  requestRefresh: (findingId: string) => Promise<void>;
  reviewCandidate: (
    candidateId: string,
    accept: boolean,
    note: string,
  ) => Promise<void>;
  cancelRefresh: () => Promise<void>;
}) {
  const [note, setNote] = useState("");
  const finding = obj.findings.find((f) => item.finding_ids.includes(f.id));
  const candidate = obj.guidance_candidates.find(
    (entry) =>
      entry.finding_id === finding?.id && entry.state === "awaiting-review",
  );
  const currentJob = job?.finding_id === finding?.id ? job : undefined;
  const jobActive =
    currentJob?.state === "queued" || currentJob?.state === "running";
  const requirement = obj.requirements.find(
    (r) => r.id === finding?.requirement_id,
  );
  const document = obj.documents.find(
    (d) => d.id === requirement?.anchor.document_id,
  );
  if (!requirement || !document) return null;
  const lines = document.content.split("\n").map((text, index) => ({
    text,
    number: index + 1,
    id: `${document.content_hash}:${index + 1}`,
  }));
  return (
    <aside className="card source-panel" aria-label="Source evidence">
      <div className="eyebrow">SOURCE EVIDENCE</div>
      <h2>Trace the decision</h2>
      <a className="source-link" href={`#source-${requirement.anchor.line}`}>
        {document.name} · line {requirement.anchor.line}
      </a>
      <blockquote>{requirement.anchor.excerpt}</blockquote>
      <p className="hint">
        Explicit requirement · version {requirement.revision} ·{" "}
        {requirement.domain}
      </p>
      <details>
        <summary>View original source</summary>
        <div className="source-text">
          {lines.map((line) => (
            <p
              id={`source-${line.number}`}
              key={line.id}
              className={
                line.number === requirement.anchor.line ? "highlight" : ""
              }
            >
              <span>
                <span className="sr-only">Line </span>
                {line.number}
              </span>
              {line.text || " "}
            </p>
          ))}
        </div>
      </details>
      <hr />
      <h3>Search scope</h3>
      <p>
        Checked {finding?.search_scope.join(" + ")} in full using the fixture
        grammar. No unprocessed sample content.
      </p>
      <h3>Technical guidance</h3>
      {finding?.evidence.length ? (
        finding.evidence.map((e) => (
          <div className="guidance" key={e.id}>
            <a href={e.url || "#"} target="_blank" rel="noreferrer">
              {e.title} ↗
            </a>
            <p>{e.claim}</p>
            <span className="hint">
              {e.mode === "live-mcp"
                ? "Reviewed live public source"
                : "Recorded public guidance"}{" "}
              · {e.retrieved_at}
              <br />
              {e.mode === "live-mcp"
                ? "Source excerpt checked; applicability accepted for this synthetic finding."
                : "Runtime research unverified."}{" "}
              Guidance is not a client obligation.
            </span>
          </div>
        ))
      ) : (
        <p>No Azure service claim is needed for this missing client input.</p>
      )}
      {finding?.rule_id === "recovery-targets" && (
        <div className="guidance">
          <h3>Public Learn refresh</h3>
          <p className="hint">
            Explicit public Microsoft Learn request. Only a fixed generic Azure
            recovery topic is sent; no bid text or paid model call.
          </p>
          <button
            type="button"
            className="secondary"
            disabled={busy || !ready || jobActive || Boolean(candidate)}
            onClick={() => void requestRefresh(finding.id)}
          >
            Refresh public guidance
          </button>
          {currentJob && (
            <p role="status">
              Refresh {currentJob.state}
              {currentJob.research_status
                ? ` · ${currentJob.research_status}`
                : ""}
              {currentJob.error ? ` · ${currentJob.error}` : ""}.
              {jobActive && (
                <button
                  type="button"
                  className="quiet"
                  onClick={() => void cancelRefresh()}
                >
                  Cancel refresh
                </button>
              )}
            </p>
          )}
          {candidate && (
            <div>
              <h3>Guidance awaiting applicability review</h3>
              <a
                href={candidate.evidence.url || "#"}
                target="_blank"
                rel="noreferrer"
              >
                {candidate.evidence.title} ↗
              </a>
              <blockquote>{candidate.evidence.excerpt}</blockquote>
              <p>{candidate.evidence.claim}</p>
              <p className="hint">
                Public source checked at {candidate.evidence.retrieved_at}. Page
                hash {candidate.evidence.source_hash?.slice(0, 12)}…
              </p>
              <label htmlFor={`guidance-note-${item.id}`}>
                Applicability reason
              </label>
              <textarea
                id={`guidance-note-${item.id}`}
                value={note}
                onChange={(event) => setNote(event.target.value)}
                minLength={5}
                maxLength={1000}
                rows={3}
              />
              <div className="actions">
                <button
                  type="button"
                  disabled={busy || note.trim().length < 5}
                  onClick={() => void reviewCandidate(candidate.id, true, note)}
                >
                  Accept guidance
                </button>
                <button
                  type="button"
                  className="secondary"
                  disabled={busy || note.trim().length < 5}
                  onClick={() =>
                    void reviewCandidate(candidate.id, false, note)
                  }
                >
                  Reject guidance
                </button>
              </div>
              <p className="hint">
                Either decision leaves dependent questions stale until they are
                reviewed and approved again.
              </p>
            </div>
          )}
        </div>
      )}
      <p className="hint">{finding?.uncertainty}</p>
    </aside>
  );
}
