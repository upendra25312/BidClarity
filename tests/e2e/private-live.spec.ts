import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";

const password = process.env.BC_SYNTHETIC_SMOKE_PASSWORD;
const folder = process.env.BC_SYNTHETIC_SMOKE_FOLDER;

test("local private folder reaches a real API and issues a synthetic workbook", async ({
  page,
}) => {
  test.skip(
    !password || !folder || process.env.BC_SYNTHETIC_SMOKE_ISOLATED !== "true",
    "Requires explicit isolated synthetic private service and folder",
  );
  if (!password || !folder) return;
  const health = await page.request.get("/api/v1/private/health");
  expect(health.ok()).toBeTruthy();
  expect(await health.json()).toMatchObject({
    mode: "local_private",
    model_calls: false,
  });

  await page.goto("/private");
  await page.getByLabel("Username").fill("smokearchitect");
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await page
    .getByLabel("New project alias")
    .fill("Synthetic London migration smoke");
  await page.getByRole("button", { name: "Create project" }).click();
  await page.getByLabel("Choose project folder").setInputFiles(folder);
  await expect(
    page.getByText("1 supported files ready.", { exact: false }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Import selected files" }).click();
  await page.getByRole("button", { name: /scope\.docx.*completed/ }).click();
  await expect(
    page.getByText("Synthetic client requires disaster recovery."),
  ).toBeVisible();
  await page
    .getByLabel(/Exact excerpt/)
    .fill("Synthetic client requires disaster recovery.");
  await page
    .getByLabel("Question to client")
    .fill("Please confirm the RTO and RPO for each migrated workload.");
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
  const [download] = await Promise.all([
    page.waitForEvent("download"),
    page.getByRole("button", { name: /Download issue 1/ }).click(),
  ]);
  expect(download.suggestedFilename()).toBe("Client_Clarifications_1.xlsx");
  const bytes = readFileSync(await download.path());
  expect(bytes.subarray(0, 2).toString()).toBe("PK");
  expect(bytes.length).toBeGreaterThan(1000);
});
