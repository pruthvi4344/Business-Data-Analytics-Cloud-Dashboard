import path from "node:path";
import { fileURLToPath } from "node:url";

import { expect, test } from "@playwright/test";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const SEED_DATA_DIR = path.resolve(__dirname, "../../seed-data");

test.beforeEach(async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill("admin@demo.dashboard");
  await page.getByLabel("Password").fill("DemoPass123!");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/dashboard$/);
  await page.goto("/imports");
});

test.describe("Imports", () => {
  test("uploading an invalid file shows a rejected state with a link to the errors", async ({ page }) => {
    const fileInput = page.locator('input[type="file"]');
    await fileInput.setInputFiles(path.join(SEED_DATA_DIR, "invalid_import_sample.csv"));

    await expect(page.getByText(/Import was rejected/)).toBeVisible({ timeout: 15_000 });
    await page.getByRole("link", { name: "Open in Data Quality Center →" }).click();

    await expect(page).toHaveURL(/\/data-quality\?run_id=/);
    await expect(page.getByText("Row-level errors")).toBeVisible();
  });

  test("uploading the same file content twice is rejected as a duplicate", async ({ page }) => {
    // Re-selecting the literal same path a second time doesn't reliably fire a native `change`
    // event (browsers/CDP dedupe an unchanged file input value), so this uses a second file with
    // byte-identical content under a different name — the backend's idempotency check is a
    // SHA-256 of the file's bytes, not its filename, so this still exercises the real behavior.
    const fileInput = page.locator('input[type="file"]');
    await fileInput.setInputFiles(path.join(SEED_DATA_DIR, "duplicate_import_sample.csv"));
    await expect(page.getByText(/Import completed|Import was rejected/)).toBeVisible({ timeout: 15_000 });

    await fileInput.setInputFiles(path.join(SEED_DATA_DIR, "duplicate_import_sample_copy.csv"));
    await expect(page.getByText(/already been imported/)).toBeVisible({ timeout: 15_000 });
  });
});
