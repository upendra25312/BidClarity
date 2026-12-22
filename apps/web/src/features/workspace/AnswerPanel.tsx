"use client";
import { useState } from "react";
import type { Clarification, Opportunity } from "@/lib/api/client";

export function AnswerPanel({
  obj,
  item,
  busy,
  ready,
  mutate,
}: {
  obj: Opportunity;
  item: Clarification;
  busy: boolean;
  ready: boolean;
  mutate: (path: string, method: string, body: unknown) => Promise<void>;
}) {
  const [response, setResponse] = useState("");
  const [source, setSource] = useState("Synthetic client response 1");
  const [date, setDate] = useState("2026-12-19");
  const [values, setValues] = useState<Record<string, string>>({});
  const [conflicting, setConflicting] = useState(false);
  return (
    <section className="card review-panel">
      <div className="eyebrow">CLIENT ANSWERS & SCOPE IMPACT</div>
      <h2>Close the decision, not just the question.</h2>
      <p>{item.question}</p>
      <p className="answer-status">
        Answer state: <strong>{item.answer_state}</strong>
      </p>
      {item.id === "Q-DR-01" && (
        <button
          type="button"
          className="secondary"
          onClick={() => {
            setResponse(
              "The required RTO is four hours. RPO and recovery location are still under review.",
            );
            setValues({ rto: "4 hours" });
          }}
        >
          Use partial-answer fixture
        </button>
      )}
      <form
        onSubmit={(e) => {
          e.preventDefault();
          void mutate(`/clarifications/${item.id}/answers`, "POST", {
            expected_revision: item.revision,
            response,
            source,
            received_on: date,
            supplied_fields: Object.fromEntries(
              Object.entries(values).filter(([, value]) => value.trim()),
            ),
            conflicting,
          });
        }}
      >
        <label htmlFor="response">Client response</label>
        <textarea
          id="response"
          value={response}
          onChange={(e) => setResponse(e.target.value)}
          required
          rows={3}
          maxLength={4000}
        />
        <div className="form-row">
          <div>
            <label htmlFor="answer-source">Response source</label>
            <input
              id="answer-source"
              value={source}
              onChange={(e) => setSource(e.target.value)}
              required
              maxLength={200}
            />
          </div>
          <div>
            <label htmlFor="received">Received on</label>
            <input
              id="received"
              type="date"
              value={date}
              onChange={(e) => setDate(e.target.value)}
              required
            />
          </div>
        </div>
        <fieldset>
          <legend>Reviewer-confirmed answer fields</legend>
          <p className="hint">
            Only fill what the response actually answers. This fixture does not
            interpret free text with AI.
          </p>
          {item.required_fields.map((field) => (
            <div key={field}>
              <label htmlFor={`field-${field}`}>
                {field.replaceAll("_", " ").toUpperCase()}
              </label>
              <input
                id={`field-${field}`}
                value={values[field] || ""}
                onChange={(e) =>
                  setValues({ ...values, [field]: e.target.value })
                }
                maxLength={1000}
                placeholder="Unanswered"
              />
            </div>
          ))}
        </fieldset>
        <label className="checkbox">
          <input
            type="checkbox"
            checked={conflicting}
            onChange={(e) => setConflicting(e.target.checked)}
          />
          This response conflicts with existing evidence
        </label>
        <button type="submit" disabled={busy || !ready}>
          Record answer & assess impact
        </button>
      </form>
      <h3>Dependent scope decisions</h3>
      {obj.decisions
        .filter((d) => d.clarification_id === item.id)
        .map((d) => (
          <div className="decision" key={d.id}>
            <strong>
              {d.freshness === "stale"
                ? "Specialist review required"
                : "Proposed scope decision"}
            </strong>
            <p>{d.text}</p>
            <p>{d.proposed_change || "Awaiting confirmed client inputs."}</p>
            <span className="hint">
              {d.owner} · {d.freshness} · {d.status}
            </span>
          </div>
        ))}
      {obj.answers
        .filter((a) => a.clarification_id === item.id)
        .map((a) => (
          <details key={a.id}>
            <summary>
              {a.received_on} · {a.state} · {a.source}
            </summary>
            <p>{a.response}</p>
          </details>
        ))}
    </section>
  );
}
