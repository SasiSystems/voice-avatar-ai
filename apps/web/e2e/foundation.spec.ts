import { expect, test } from "@playwright/test";

test("shows the Phase 1 foundation and API connection state", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "A voice that meets you in the moment." })).toBeVisible();
  await expect(page.getByText("This screen reports the real API health endpoint. No conversation or avatar response is simulated.")).toBeVisible();
  await expect(page.getByTestId("api-state")).toHaveText(/^(API online|API unavailable)$/);
});