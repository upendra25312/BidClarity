"use client";
import { useState } from "react";
import { Badge } from "@/components/ui/Badge";
import type {
  Clarification,
  Opportunity,
  ReviewCommand,
} from "@/lib/api/client";

export function ReviewPanel({
  item,
  obj,
  busy,
  ready,
  mutate,
}: {
  item: Clarification;
  obj: Opportunity;
  busy: boolean;
  ready: boolean;
  mutate: (path: string, method: string, body: unknown) => Promise<void>;
}) {
  const [question, setQuestion] = useState(item.question);
  const [owner, setOwner] = useState(item.owner);
  const [rationale, setRationale] = useState(item.rationale);
  const [disposition, setDisposition] = useState<ReviewCommand["disposition"]>(
    item.disposition,
  );
  const finding = obj.findings.find((f) => item.finding_ids.includes(f.id));
  const changed =
    question !== item.question ||
    owner !== item.owner ||
    rationale !== item.rationale ||
    disposition !== item.disposition;
  return (
    <section className="card review-panel" aria-label="Clarification review">
      <div className="section-top">
        <span className="eyebrow">{item.id} · BID-STAGE DECISION</span>
        <Badge tone={item.freshness === "stale" ? "amber" : "green"}>
          {item.freshness}
        </Badge>
      </div>
      <h2>{finding?.title}</h2>
      <p className="impact">{finding?.impact}</p>
      <div className="state-strip">
        <span>
          Review <strong>{item.review_state}</strong>
        </span>
        <span>
          Answer <strong>{item.answer_state}</strong>
        </span>
        <span>
          Revision <strong>{item.revision}</strong>
        </span>
      </div>
      {item.stale_reason && (
        <p className="alert">
          {item.stale_reason}. Review and save the current content before
          approving again.
        </p>
      )}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void mutate(`/clarifications/${item.id}`, "PATCH", {
            expected_revision: item.revision,
            question,
            owner,
            rationale,
            disposition,
          });
        }}
      >
        <label htmlFor="question">Proposed client question</label>
        <textarea
          id="question"
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          required
          minLength={5}
          maxLength={2000}
          rows={4}
        />
        <div className="form-row">
          <div>
            <label htmlFor="disposition">Disposition</label>
            <select
              id="disposition"
              value={disposition}
              onChange={(e) =>
                setDisposition(e.target.value as ReviewCommand["disposition"])
              }
            >
              <option value="ask-client">Ask client</option>
              <option value="internal-decision">Internal decision</option>
              <option value="assume">Assume</option>
              <option value="defer">Defer</option>
              <option value="dismiss">Dismiss</option>
            </select>
          </div>
          <div>
            <label htmlFor="owner">Primary owner</label>
            <select
              id="owner"
              value={owner}
              onChange={(e) => setOwner(e.target.value)}
            >
              {Object.values(obj.team_map).map((role) => (
                <option key={role}>{role}</option>
              ))}
            </select>
          </div>
        </div>
        <label htmlFor="rationale">Internal review rationale</label>
        <textarea
          id="rationale"
          value={rationale}
          onChange={(e) => setRationale(e.target.value)}
          required
          maxLength={2000}
          rows={3}
        />
        <p className="hint">
          Contributors: {item.contributors.join(", ")}. Internal rationale is
          excluded from client workbooks.
        </p>
        <div className="actions">
          <button type="submit" className="secondary" disabled={busy || !ready}>
            Save review
          </button>
          <button
            type="button"
            disabled={
              busy ||
              !ready ||
              changed ||
              item.freshness === "stale" ||
              item.review_state === "approved" ||
              item.answer_state === "conflicting"
            }
            onClick={() =>
              void mutate(`/clarifications/${item.id}/approve`, "POST", {
                expected_revision: item.revision,
                evidence_digest: item.evidence_digest,
              })
            }
          >
            {item.review_state === "approved"
              ? "Revision approved ✓"
              : `Approve revision ${item.revision}`}
          </button>
        </div>
        {changed && (
          <p className="hint">
            Save your changes before approving this revision.
          </p>
        )}
      </form>
    </section>
  );
}
