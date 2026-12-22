"use client";
import { useState } from "react";
import {
  download,
  type IssueInfo,
  type Opportunity,
  type Preview,
  request,
} from "@/lib/api/client";

export function ExportPanel({
  obj,
  ready,
  refresh,
  report,
}: {
  obj: Opportunity;
  ready: boolean;
  refresh: () => Promise<void>;
  report: (message: string) => void;
}) {
  const [preview, setPreview] = useState<Preview>();
  const [key, setKey] = useState("");
  const [busy, setBusy] = useState(false);
  async function perform(action: () => Promise<void>) {
    setBusy(true);
    try {
      await action();
    } catch (e) {
      report((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="card export-panel">
      <div>
        <div className="eyebrow">NUMBERED REGISTERS</div>
        <h2>Review. Approve. Issue.</h2>
        <p>
          Client files contain current approved questions, safe RFP references
          and response fields. Internal review is a separate download.
        </p>
      </div>
      <button
        type="button"
        className="secondary"
        disabled={busy || !ready}
        onClick={() =>
          void perform(async () => {
            setPreview(
              await request<Preview>(
                `/opportunities/${obj.id}/exports/preview`,
              ),
            );
            setKey(crypto.randomUUID());
          })
        }
      >
        Preview client export
      </button>
      {preview && (
        <div className="export-preview">
          <h3>Client export preview · {preview.rows.length} eligible</h3>
          <p className="hint">{preview.excluded} excluded from this issue.</p>
          {preview.rows.map((row) => (
            <div key={row.reference}>
              <strong>{row.reference}</strong>
              <p>{row.question}</p>
              <span className="hint">{row.rfp_reference}</span>
            </div>
          ))}
          <button
            type="button"
            disabled={
              busy ||
              !ready ||
              !preview.rows.length ||
              preview.opportunity_revision !== obj.revision
            }
            onClick={() =>
              void perform(async () => {
                await request<IssueInfo>(
                  `/opportunities/${obj.id}/issues`,
                  "POST",
                  {
                    expected_revision: preview.opportunity_revision,
                    idempotency_key: key,
                  },
                );
                setPreview(undefined);
                await refresh();
              })
            }
          >
            Issue immutable register
          </button>
          {preview.opportunity_revision !== obj.revision && (
            <p className="hint">
              Workspace changed. Refresh the preview before issuing.
            </p>
          )}
        </div>
      )}
      {obj.issues.map((issue) => (
        <div className="issue" key={issue.id}>
          <div>
            <strong>Issue {String(issue.number).padStart(3, "0")}</strong>
            <p className="hint">
              {issue.question_count} questions · Immutable snapshot
            </p>
          </div>
          <div className="actions">
            <button
              type="button"
              disabled={busy}
              onClick={() =>
                void perform(() => download(obj.id, issue, "client"))
              }
            >
              Download client workbook
            </button>
            <button
              type="button"
              className="secondary"
              disabled={busy}
              onClick={() =>
                void perform(() => download(obj.id, issue, "internal"))
              }
            >
              Download internal review
            </button>
          </div>
        </div>
      ))}
    </section>
  );
}
