import { expect, test } from "@playwright/test";

test.beforeEach(async ({ page }) => {
  await page.goto("/login");
  await page.getByLabel("Email").fill("analyst@demo.dashboard");
  await page.getByLabel("Password").fill("DemoPass123!");
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL(/\/dashboard$/);
});

test.describe("Dashboard", () => {
  test("shows KPI cards and opens the metric definition drawer", async ({ page }) => {
    const revenueCard = page.getByRole("button", { name: /Revenue/ }).first();
    await expect(revenueCard).toBeVisible();
    await revenueCard.click();

    await expect(page.getByText("Metric definition")).toBeVisible();
    await expect(page.getByText(/SUM\(order_items/)).toBeVisible();

    await page.getByRole("button", { name: "Close" }).click();
    await expect(page.getByText("Metric definition")).not.toBeVisible();
  });

  test("drills from the dashboard trend into Analytics with filters carried over", async ({ page }) => {
    await page.getByText("Drill into records →").click();
    await expect(page).toHaveURL(/\/analytics\?date_from=/);
    await expect(page.getByText("Matching orders")).toBeVisible();
  });

  test("navigates to the Data Quality Center from the quality strip", async ({ page }) => {
    await page.getByRole("link", { name: "Open data quality center" }).click();
    await expect(page).toHaveURL(/\/data-quality$/);
    await expect(page.getByText("Data Quality Center")).toBeVisible();
  });
});

test.describe("Analytics filtering", () => {
  test("filtering by an order status updates the results and the URL", async ({ page }) => {
    await page.goto("/analytics");
    await page.getByLabel("Order status").selectOption("CANCELLED");

    await expect(page).toHaveURL(/status=CANCELLED/);
    await expect(page.getByText("Matching orders")).toBeVisible();
  });

  test("clearing filters resets the URL", async ({ page }) => {
    await page.goto("/analytics?status=CANCELLED");
    await page.getByRole("button", { name: "Clear filters" }).click();
    await expect(page).toHaveURL(/\/analytics$/);
  });
});
