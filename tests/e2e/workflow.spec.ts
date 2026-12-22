import { readFile } from "node:fs/promises";
import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

async function start(page: Page) {
  await page.goto("/opportunities");
  await page.getByRole("button", { name: "Start synthetic review" }).click();
  await expect(
    page.getByRole("heading", { name: "Recovery targets are missing" }),
  ).toBeVisible();
  await expect(page.getByText("Sample ready for review")).toBeVisible();
}

test("synthetic source → exact approval → safe issue → partial answer → targeted stale decision", async ({
  page,
}) => {
  await start(page);
  await expect(
    page.getByText("NET-01: answered in annexure.md", { exact: false }),
  ).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Refresh public guidance" }),
  ).toBeEnabled();
  await expect(
    page.getByText("Runtime research unverified.", { exact: false }),
  ).toBeVisible();
  await page.getByText("View original source", { exact: true }).click();
  await expect(page.locator(".source-text .highlight")).toContainText(
    "The platform must provide disaster recovery",
  );
  await page
    .getByRole("button", { name: "Approve revision 1", exact: true })
    .click();
  await expect(
    page.getByRole("button", { name: "Revision approved" }),
  ).toBeDisabled();
  await page.reload();
  await expect(
    page.getByRole("button", { name: "Revision approved" }),
  ).toBeDisabled();
  await page.screenshot({
    path: "test-results/review-desktop.png",
    fullPage: true,
  });
  const accessibility = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
    .analyze();
  expect(accessibility.violations).toEqual([]);
  await page.getByRole("link", { name: "Clarifications", exact: true }).click();
  await page.getByRole("button", { name: "Preview client export" }).click();
  await expect(
    page.getByRole("heading", { name: "Client export preview · 1 eligible" }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Issue immutable register" }).click();
  await expect(page.getByText("Issue 001", { exact: true })).toBeVisible();
  const firstDownload = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download client workbook" }).click();
  const first = await firstDownload;
  expect(first.suggestedFilename()).toBe("Client_Clarifications_001.xlsx");
  const firstPath = await first.path();
  if (!firstPath) throw new Error("Expected local workbook");
  const before = await readFile(firstPath);
  expect(before.subarray(0, 2).toString()).toBe("PK");
  await page.getByRole("link", { name: "Answers & decisions" }).click();
  await page
    .getByRole("button", { name: "Use partial-answer fixture" })
    .click();
  await page
    .getByRole("button", { name: "Record answer & assess impact" })
    .click();
  await expect(page.locator(".answer-status")).toContainText("partial");
  await expect(
    page.getByText("Specialist review required", { exact: true }),
  ).toBeVisible();
  await expect(page.locator(".decision")).toContainText(
    "recovery_location, rpo",
  );
  await page.getByRole("link", { name: "Clarifications", exact: true }).click();
  await page.getByRole("button", { name: "Preview client export" }).click();
  await expect(
    page.getByRole("heading", { name: "Client export preview · 0 eligible" }),
  ).toBeVisible();
  const afterDownload = page.waitForEvent("download");
  await page.getByRole("button", { name: "Download client workbook" }).click();
  const after = await afterDownload;
  const afterPath = await after.path();
  if (!afterPath) throw new Error("Expected immutable workbook");
  expect(await readFile(afterPath)).toEqual(before);
});

test("keyboard review, editing invalidates approval and mobile layout", async ({
  page,
}) => {
  await page.goto("/opportunities");
  await page.keyboard.press("Tab");
  await expect(
    page.getByRole("link", { name: "Skip to content" }),
  ).toBeFocused();
  await page.keyboard.press("Enter");
  await page.getByRole("button", { name: "Start synthetic review" }).click();
  await expect(
    page.getByRole("button", { name: "Approve revision 1", exact: true }),
  ).toBeEnabled();
  await page
    .getByRole("button", { name: "Approve revision 1", exact: true })
    .focus();
  await page.keyboard.press("Enter");
  await expect(
    page.getByRole("button", { name: "Revision approved" }),
  ).toBeDisabled();
  await page
    .getByLabel("Proposed client question")
    .fill(
      "Please confirm the workload recovery targets and permitted recovery location.",
    );
  await page.getByRole("button", { name: "Save review" }).click();
  await expect(
    page.getByRole("button", { name: "Approve revision 2" }),
  ).toBeEnabled();
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(
    page.getByRole("heading", { name: "Recovery targets are missing" }),
  ).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBeTruthy();
  expect(
    (
      await new AxeBuilder({ page })
        .withTags(["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"])
        .analyze()
    ).violations,
  ).toEqual([]);
  await page.screenshot({
    path: "test-results/review-mobile.png",
    fullPage: true,
  });
});

test("a second browser session cannot open the first opportunity", async ({
  page,
  browser,
}) => {
  await start(page);
  const url = page.url();
  const otherContext = await browser.newContext();
  const other = await otherContext.newPage();
  await other.goto(url);
  await expect(other.getByRole("main").getByRole("alert")).toHaveText(
    "Opportunity not found",
  );
  await otherContext.close();
});
