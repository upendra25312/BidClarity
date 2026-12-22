import { expect, test } from "@playwright/test";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { basename, dirname, join, resolve } from "node:path";

test("private UI supports a synthetic login, scoped document review and deletion with a mocked API", async ({
  page,
}) => {
  let project: { id: string; name: string; role: string } | null = null;
  let document: {
    id: string;
    name: string;
    sha256: string;
    extraction_status: string;
    unprocessed: string[];
  } | null = null;
  let questions: Array<Record<string, unknown>> = [];
  let issues: Array<Record<string, unknown>> = [];
  await page.route("**/api/v1/private/**", async (route) => {
    const request = route.request();
    const path = new URL(request.url()).pathname;
    const method = request.method();
    let status = 200;
    let body: unknown = {};
    if (path.endsWith("/login") && method === "POST")
      body = { token: "synthetic-token", mode: "local_private" };
    else if (path.endsWith("/projects") && method === "GET")
      body = project ? [project] : [];
    else if (path.endsWith("/projects") && method === "POST") {
      project = { id: "project-1", name: "Synthetic team bid", role: "owner" };
      body = project;
      status = 201;
    } else if (path.endsWith("/documents") && method === "GET")
      body = document ? [document] : [];
    else if (path.endsWith("/questions") && method === "GET") body = questions;
    else if (path.endsWith("/issues") && method === "GET") body = issues;
    else if (path.endsWith("/issues/preview") && method === "GET")
      body = {
        digest: "c".repeat(64),
        rows: [
          {
            reference: "Q-001",
            question: questions[0]?.question,
            source_document: "sample.pdf",
          },
        ],
      };
    else if (path.endsWith("/questions") && method === "POST") {
      const submitted = request.postDataJSON();
      questions = [
        {
          id: "question-1",
          document_sha256: "a".repeat(64),
          revision: 1,
          state: "draft",
          ...submitted,
        },
      ];
      body = questions[0];
      status = 201;
    } else if (path.endsWith("/question-1/approve") && method === "POST") {
      questions = [{ ...questions[0], state: "approved" }];
      body = questions[0];
    } else if (path.endsWith("/issues") && method === "POST") {
      issues = [
        { id: "issue-1", number: 1, question_count: 1, sha256: "b".repeat(64) },
      ];
      body = issues[0];
      status = 201;
    } else if (path.endsWith("/documents") && method === "POST") {
      document = {
        id: "document-1",
        name: "sample.pdf",
        sha256: "a".repeat(64),
        extraction_status: "completed",
        unprocessed: [],
      };
      body = document;
      status = 201;
    } else if (path.endsWith("/document-1") && method === "GET")
      body = { ...document, text: "Synthetic recovery clause" };
    else if (path.endsWith("/document-1") && method === "DELETE") {
      document = null;
      status = 204;
    }
    await route.fulfill({
      status,
      contentType: "application/json",
      body: status === 204 ? "" : JSON.stringify(body),
    });
  });
  await page.goto("/private");
  await page.getByLabel("Username").fill("architect");
  await page.getByLabel("Password").fill("synthetic-password");
  await page.getByRole("button", { name: "Sign in" }).click();
  await page.getByLabel("New project alias").fill("Synthetic team bid");
  await page.getByRole("button", { name: "Create project" }).click();
  const folder = mkdtempSync(join(tmpdir(), "bidclarity-synthetic-folder-"));
  writeFileSync(join(folder, "sample.pdf"), "%PDF-synthetic");
  await page.getByLabel("Choose project folder").setInputFiles(folder);
  if (
    resolve(dirname(folder)) !== resolve(tmpdir()) ||
    !basename(folder).startsWith("bidclarity-synthetic-folder-")
  )
    throw new Error("Unexpected test folder path");
  rmSync(folder, { recursive: true });
  await expect(page.getByText("1 supported files ready.")).toBeVisible();
  await page.getByRole("button", { name: "Import selected files" }).click();
  await page.getByRole("button", { name: /sample.pdf · completed/ }).click();
  await expect(page.getByText("Synthetic recovery clause")).toBeVisible();
  await page.getByLabel(/Exact excerpt/).fill("Synthetic recovery clause");
  await page
    .getByLabel("Question to client")
    .fill("Please confirm the migration recovery targets.");
  await page
    .getByLabel("Why this affects the bid")
    .fill("Recovery design and capacity");
  await page.getByRole("button", { name: "Save draft question" }).click();
  await expect(
    page.getByText("Source-linked draft saved for review."),
  ).toBeVisible();
  await page.getByRole("button", { name: "Approve for client" }).click();
  await page.getByRole("button", { name: "Preview client workbook" }).click();
  await expect(
    page.getByRole("heading", { name: "Client workbook preview" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Issue client workbook" }).click();
  await expect(
    page.getByRole("button", { name: /Download issue 1/ }),
  ).toBeVisible();
  page.on("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete", exact: true }).click();
  await expect(
    page.getByText(
      "Document, linked questions and stored workbook issues deleted from the application database.",
    ),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: /sample.pdf · completed/ }),
  ).toHaveCount(0);
});
