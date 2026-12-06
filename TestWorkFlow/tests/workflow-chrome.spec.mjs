import { test, expect } from "@playwright/test";
test.describe("TestWorkFlow chrome", () => {
  test("collapsible sections, compact menu, print layout", async ({ page }) => {
    const errors = [];
    page.on("pageerror", (e) => errors.push(String(e)));

    await page.goto("/TestWorkFlow/");

    await expect(page.locator(".tw-page-tools")).toBeVisible();
    await expect(page.locator("#sec-order")).toHaveClass(/is-open/);

    const panel = page.locator("#im-menu-panel .im-main");
    await expect(panel).toBeHidden();

    await page.locator("#im-menu-btn").click();
    await expect(panel).toBeVisible();

    await page.locator("#tw-collapse-all").click();
    await expect(page.locator("#sec-order")).not.toHaveClass(/is-open/);
    await expect(page.locator("#sec-order .tw-sec-trigger")).toHaveAttribute(
      "aria-expanded",
      "false"
    );

    await page.locator("#sec-order .tw-sec-trigger").click();
    await expect(page.locator("#sec-order")).toHaveClass(/is-open/);

    await page.emulateMedia({ media: "print" });
    await expect(page.locator("#im-menu-btn")).toBeHidden();
    await expect(page.locator("#sec-order .tw-sec-body")).toBeVisible();
    await expect(page.locator("#tw-fill-pod1")).toBeHidden();

    expect(errors).toEqual([]);
  });
});