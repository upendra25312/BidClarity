import type { components } from "./generated/schema";

export type Opportunity = components["schemas"]["Opportunity"];
export type Clarification = components["schemas"]["Clarification"];
export type Job = components["schemas"]["Job"];
export type Preview = components["schemas"]["Preview"];
export type IssueInfo = components["schemas"]["IssueInfo"];
export type ReviewCommand = components["schemas"]["ReviewCommand"];
export type AnswerCommand = components["schemas"]["AnswerCommand"];
export type Document = components["schemas"]["Document"];
export type Requirement = components["schemas"]["Requirement"];

const key = "bidclarity-fixture-session";
let pending: Promise<string> | undefined;
async function token(): Promise<string> {
  const existing = sessionStorage.getItem(key);
  if (existing) return existing;
  if (!pending)
    pending = fetch("/api/v1/sessions", { method: "POST" })
      .then(async (response) => {
        if (!response.ok)
          throw new Error(
            "Could not start a synthetic session. Check API readiness.",
          );
        const session: components["schemas"]["SessionInfo"] =
          await response.json();
        sessionStorage.setItem(key, session.token);
        return session.token;
      })
      .finally(() => {
        pending = undefined;
      });
  return pending;
}

export async function request<T>(
  path: string,
  method = "GET",
  body?: unknown,
): Promise<T> {
  const response = await fetch(`/api/v1${path}`, {
    method,
    headers: {
      Authorization: `Bearer ${await token()}`,
      "Content-Type": "application/json",
    },
    body: body === undefined ? undefined : JSON.stringify(body),
    cache: "no-store",
  });
  if (!response.ok) {
    if (response.status === 401) sessionStorage.removeItem(key);
    const error = await response.json().catch(() => ({}));
    throw new Error(
      typeof error.detail === "string"
        ? error.detail
        : `Request failed (${response.status}). Check the entered values.`,
    );
  }
  return response.json();
}

export async function download(
  oid: string,
  issue: IssueInfo,
  audience: "client" | "internal",
) {
  const response = await fetch(
    `/api/v1/opportunities/${oid}/issues/${issue.id}/${audience}`,
    {
      headers: { Authorization: `Bearer ${await token()}` },
    },
  );
  if (!response.ok)
    throw new Error(`Download unavailable (${response.status})`);
  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement("a");
  link.href = url;
  link.download = `${audience === "client" ? "Client_Clarifications" : "Internal_Review"}_${String(issue.number).padStart(3, "0")}.xlsx`;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
