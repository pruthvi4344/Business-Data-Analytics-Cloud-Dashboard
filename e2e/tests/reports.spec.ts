import { expect, test } from "@playwright/test";

test.beforeEach(async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill("manager@demo.dashboard");
  await page.getByLabel("Password").fill("DemoPass123!");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/dashboard$/);
  await page.goto("/reports");
});

test.describe("Reports export", () => {
  test("exports a CSV report and shows a success message", async ({ page }) => {
    const downloadPromise = page.waitForEvent("download");
    await page.getByRole("button", { name: "Export CSV" }).click();

    const download = await downloadPromise;
    expect(download.suggestedFilename()).toMatch(/^sales-report-.*\.csv$/);
    await expect(page.getByText("Report downloaded successfully.")).toBeVisible();
  });
});
