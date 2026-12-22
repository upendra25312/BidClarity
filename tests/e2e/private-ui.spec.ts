import { expect, test } from "@playwright/test";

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
    else if (path.endsWith("/documents") && method === "POST") {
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
  await page.getByLabel(/PDF, DOCX or XLSX/).setInputFiles({
    name: "sample.pdf",
    mimeType: "application/pdf",
    buffer: Buffer.from("%PDF-synthetic"),
  });
  await page.getByRole("button", { name: /sample.pdf · completed/ }).click();
  await expect(page.getByText("Synthetic recovery clause")).toBeVisible();
  page.on("dialog", (dialog) => dialog.accept());
  await page.getByRole("button", { name: "Delete", exact: true }).click();
  await expect(
    page.getByText("Document deleted from the application database."),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: /sample.pdf · completed/ }),
  ).toHaveCount(0);
});
