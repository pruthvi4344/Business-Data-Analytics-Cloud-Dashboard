import { expect, test } from "@playwright/test";

test.describe("Role-based access in the UI", () => {
  test("an analyst does not see the Admin nav item and is blocked from /admin/users directly", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email").fill("analyst@demo.dashboard");
    await page.getByLabel("Password").fill("DemoPass123!");
    await page.getByRole("button", { name: "Sign in" }).click();
    await expect(page).toHaveURL(/\/dashboard$/);

    await expect(page.getByRole("link", { name: /Admin/ })).toHaveCount(0);

    await page.goto("/admin/users");
    await expect(page.getByText("Access restricted")).toBeVisible();
  });

  test("a manager cannot see the Imports nav item and is blocked from /imports directly", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email").fill("manager@demo.dashboard");
    await page.getByLabel("Password").fill("DemoPass123!");
    await page.getByRole("button", { name: "Sign in" }).click();
    await expect(page).toHaveURL(/\/dashboard$/);

    await expect(page.getByRole("link", { name: "Imports" })).toHaveCount(0);

    await page.goto("/imports");
    await expect(page.getByText("Access restricted")).toBeVisible();
  });

  test("an admin can reach the user administration page and create a user", async ({ page }) => {
    await page.goto("/login");
    await page.getByLabel("Email").fill("admin@demo.dashboard");
    await page.getByLabel("Password").fill("DemoPass123!");
    await page.getByRole("button", { name: "Sign in" }).click();
    await expect(page).toHaveURL(/\/dashboard$/);

    await page.getByRole("link", { name: "Admin · Users" }).click();
    await expect(page).toHaveURL(/\/admin\/users$/);

    const uniqueEmail = `e2e-${Date.now()}@demo.dashboard`;
    await page.getByLabel("Email").fill(uniqueEmail);
    await page.getByLabel("Full name").fill("E2E Test User");
    await page.getByLabel("Password").fill("SecurePass123!");
    await page.getByRole("button", { name: "Add user" }).click();

    await expect(page.getByText(uniqueEmail)).toBeVisible({ timeout: 10_000 });
  });
});
