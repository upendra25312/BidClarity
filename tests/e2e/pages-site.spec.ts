import { readFile } from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { expect, test } from "@playwright/test";

test("static Pages preview issues an immutable synthetic snapshot and stales review", async ({
  page,
}) => {
  const file = path.resolve("apps/web/pages-site/index.html");
  await page.goto(pathToFileURL(file).href);
  await expect(
    page.getByRole("heading", { name: /Clarity before commitment/i }),
  ).toBeVisible();
  await expect(page.getByText("SYNTHETIC · BROWSER ONLY")).toBeVisible();
  await page.getByRole("button", { name: "Approve this question" }).click();
  await page.getByRole("button", { name: /AI-01 · DATA & AI/ }).click();
  await page.getByRole("button", { name: "Approve this question" }).click();
  const issued = page.waitForEvent("download");
  await page.getByRole("button", { name: "Issue sample CSV" }).click();
  const firstDownload = await issued;
  const firstCsv = await readFile(await firstDownload.path(), "utf8");
  expect(firstCsv).toContain(
    "Confirm the required recovery point objective and recovery location",
  );
  await page.getByRole("button", { name: "Apply sample RPO answer" }).click();
  await expect(page.getByText("Stale after answer")).toBeVisible();
  await expect(page.getByText("REVIEW REVISION 2")).toBeVisible();
  const second = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download issued snapshot" }).click();
  const secondDownload = await second;
  expect(await readFile(await secondDownload.path(), "utf8")).toBe(firstCsv);
  await expect(
    page.getByRole("button", { name: "Issue sample CSV" }),
  ).toBeDisabled();
});
