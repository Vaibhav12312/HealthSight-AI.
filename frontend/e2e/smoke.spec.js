import { test, expect } from "@playwright/test";

test.describe("HealthSight AI E2E Workflows", () => {
  test("redirects unauthenticated visitors to login page", async ({ page }) => {
    await page.goto("/");
    await expect(page).toHaveURL(/\/login/);
    await expect(page.getByRole("heading", { name: /HealthSight AI/i })).toBeVisible();
  });

  test("navigates to registration and password recovery pages", async ({ page }) => {
    await page.goto("/login");
    await page.getByRole("link", { name: /Create account/i }).click();
    await expect(page).toHaveURL(/\/register/);
    await page.goto("/login");
    await page.getByRole("link", { name: /Forgot password/i }).click();
    await expect(page).toHaveURL(/\/forgot-password/);
  });
});
