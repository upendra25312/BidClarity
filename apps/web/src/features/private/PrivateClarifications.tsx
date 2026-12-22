"use client";

import { useCallback, useEffect, useState } from "react";
import type { components } from "@/lib/api/generated/schema";
import { privateApi } from "./privateApi";

type Project = components["schemas"]["PrivateProject"];
type Document = components["schemas"]["PrivateDocumentDetail"];
type Question = components["schemas"]["PrivateQuestion"];
type Issue = components["schemas"]["PrivateIssue"];
type Preview = components["schemas"]["PrivateIssuePreview"];

export function PrivateClarifications({
  project,
  opened,
  token,
  sourceVersion,
}: {
  project: Project;
  opened: Document | null;
  token: string;
  sourceVersion: string;
}) {
  const [questions, setQuestions] = useState<Question[]>([]);
  const [issues, setIssues] = useState<Issue[]>([]);
  const [excerpt, setExcerpt] = useState("");
  const [question, setQuestion] = useState("");
  const [impact, setImpact] = useState("");
  const [editing, setEditing] = useState<Question | null>(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  const [preview, setPreview] = useState<Preview | null>(null);
  const base = `/projects/${project.id}`;

  const refresh = useCallback(async () => {
    // Recheck approvals when the project's document inventory changes.
    void sourceVersion;
    const [nextQuestions, nextIssues] = await Promise.all([
      privateApi<Question[]>(`${base}/questions`, token),
      privateApi<Issue[]>(`${base}/issues`, token),
    ]);
    setQuestions(nextQuestions);
    setIssues(nextIssues);
  }, [base, token, sourceVersion]);

  useEffect(() => {
    setPreview(null);
    void refresh().catch((cause) => setError((cause as Error).message));
  }, [refresh]);

  async function action(task: () => Promise<void>) {
    setBusy(true);
    setPreview(null);
    setError("");
    setNotice("");
    try {
      await task();
      await refresh();
    } catch (cause) {
      setError((cause as Error).message);
    } finally {
      setBusy(false);
    }
  }

  async function download(issue: Issue) {
    const response = await fetch(
      `/api/v1/private${base}/issues/${issue.id}/workbook`,
      { headers: { Authorization: `Bearer ${token}` }, cache: "no-store" },
    );
    if (!response.ok) throw new Error("Issued workbook unavailable");
    const url = URL.createObjectURL(await response.blob());
    const link = document.createElement("a");
    link.href = url;
    link.download = `Client_Clarifications_${issue.number}.xlsx`;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  return (
    <section className="private-clarifications">
      <h3>Client clarification register</h3>
      <p>
        Read all documents and amendments before asking. Draft questions
        yourself from an exact source excerpt. The app checks the excerpt and
        protects approval revisions; it does not judge whether a question is
        necessary.
      </p>
      {error && <p role="alert">{error}</p>}
      {notice && <p role="status">{notice}</p>}
      <form
        onSubmit={(event) => {
          event.preventDefault();
          if (!opened && !editing) {
            setError("Open a source document first");
            return;
          }
          void action(async () => {
            if (editing) {
              await privateApi(
                `${base}/questions/${editing.id}`,
                token,
                "PUT",
                JSON.stringify({
                  expected_revision: editing.revision,
                  question,
                  impact,
                }),
                { "Content-Type": "application/json" },
              );
              setNotice("Question revised. Its approval is now draft.");
            } else if (opened) {
              await privateApi(
                `${base}/questions`,
                token,
                "POST",
                JSON.stringify({
                  document_id: opened.id,
                  excerpt,
                  question,
                  impact,
                }),
                { "Content-Type": "application/json" },
              );
              setNotice("Source-linked draft saved for review.");
            }
            setEditing(null);
            setExcerpt("");
            setQuestion("");
            setImpact("");
          });
        }}
      >
        <label htmlFor="private-excerpt">
          Exact excerpt from{" "}
          {editing ? "the linked source" : opened?.name || "an opened document"}
        </label>
        {!editing && (
          <button
            type="button"
            className="secondary"
            disabled={!opened || busy}
            onClick={() => {
              const selectedText = window.getSelection()?.toString() || "";
              if (
                opened?.text.includes(selectedText) &&
                selectedText.length >= 12
              )
                setExcerpt(selectedText);
              else
                setError(
                  "Select at least 12 characters from the opened extraction",
                );
            }}
          >
            Use selected text
          </button>
        )}
        <textarea
          id="private-excerpt"
          value={editing ? editing.excerpt : excerpt}
          onChange={(event) => setExcerpt(event.target.value)}
          disabled={Boolean(editing)}
          rows={3}
          required
        />
        <label htmlFor="private-question">Question to client</label>
        <textarea
          id="private-question"
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          minLength={15}
          rows={3}
          required
        />
        <label htmlFor="private-impact">Why this affects the bid</label>
        <textarea
          id="private-impact"
          value={impact}
          onChange={(event) => setImpact(event.target.value)}
          minLength={5}
          rows={2}
          required
        />
        <button type="submit" disabled={busy || (!opened && !editing)}>
          {editing ? "Save revision" : "Save draft question"}
        </button>
        {editing && (
          <button
            type="button"
            className="secondary"
            onClick={() => {
              setEditing(null);
              setQuestion("");
              setImpact("");
            }}
          >
            Cancel edit
          </button>
        )}
      </form>
      <h4>Drafts and approvals</h4>
      <div className="private-list">
        {questions.map((item) => (
          <article className="private-question" key={item.id}>
            <strong>
              {item.state} · revision {item.revision}
            </strong>
            <p>{item.question}</p>
            <small>Source: {item.excerpt}</small>
            <p>Bid impact: {item.impact}</p>
            <button
              type="button"
              className="secondary"
              disabled={busy}
              onClick={() => {
                setEditing(item);
                setQuestion(item.question);
                setImpact(item.impact);
                setExcerpt(item.excerpt);
              }}
            >
              Edit
            </button>
            {project.role === "owner" && item.state === "draft" && (
              <button
                type="button"
                disabled={busy}
                onClick={() =>
                  void action(async () => {
                    await privateApi(
                      `${base}/questions/${item.id}/approve`,
                      token,
                      "POST",
                      JSON.stringify({ expected_revision: item.revision }),
                      { "Content-Type": "application/json" },
                    );
                    setNotice("Exact question revision approved.");
                  })
                }
              >
                Approve for client
              </button>
            )}
          </article>
        ))}
      </div>
      {project.role === "owner" && (
        <button
          type="button"
          className="secondary"
          disabled={
            busy || !questions.some((item) => item.state === "approved")
          }
          onClick={() => {
            setBusy(true);
            setError("");
            void privateApi<Preview>(`${base}/issues/preview`, token)
              .then(setPreview)
              .catch((cause) => setError((cause as Error).message))
              .finally(() => setBusy(false));
          }}
        >
          Preview client workbook
        </button>
      )}
      {preview && (
        <div className="private-preview">
          <h4>Client workbook preview</h4>
          <p>
            Only these columns will appear in the client workbook. Review every
            question and source filename before issuing.
          </p>
          <table>
            <thead>
              <tr>
                <th>Reference</th>
                <th>Question</th>
                <th>Source document</th>
              </tr>
            </thead>
            <tbody>
              {preview.rows.map((row) => (
                <tr key={row.reference}>
                  <td>{row.reference}</td>
                  <td>{row.question}</td>
                  <td>{row.source_document}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {project.role === "owner" && preview && (
        <button
          type="button"
          disabled={busy}
          onClick={() =>
            void action(async () => {
              const issued = await privateApi<Issue>(
                `${base}/issues`,
                token,
                "POST",
                JSON.stringify({ preview_digest: preview.digest }),
                { "Content-Type": "application/json" },
              );
              setNotice(
                `Issued register ${issued.number} with ${issued.question_count} approved questions.`,
              );
            })
          }
        >
          Issue client workbook
        </button>
      )}
      <h4>Issued workbooks</h4>
      <div className="private-list">
        {issues.map((item) => (
          <button
            type="button"
            className="secondary"
            key={item.id}
            onClick={() => void action(() => download(item))}
          >
            Download issue {item.number} · {item.question_count} questions
          </button>
        ))}
      </div>
    </section>
  );
}
