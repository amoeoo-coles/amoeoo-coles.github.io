import { test, expect } from "@playwright/test";

test.describe("TestWorkFlow OnlyDetail", () => {
  test("interactive workflow, Fill Pod 1, previews, print layout", async ({ page }) => {
    const errors = [];
    page.on("pageerror", (e) => errors.push(String(e)));

    await page.goto("/TestWorkFlow/OnlyDetail/");

    await expect(page.locator(".tw-page-tools")).toBeVisible();
    await expect(page.locator("#sec-interactive")).toHaveClass(/is-open/);
    await expect(page.locator("#tw-fill-pod1")).toBeVisible();
    await expect(page.locator("#tw-preview-body")).toBeVisible();

    await page.evaluate(() => {
      const el = document.querySelector("#fld-vlan-static-name");
      if (!el) throw new Error("missing vlan static name field");
      el.value = "custom_vlan_pool_name";
      el.dispatchEvent(new Event("input", { bubbles: true }));
    });
    await expect(page.locator("#tw-preview-body")).toContainText(
      "custom_vlan_pool_name"
    );
    const nameInput = page.locator("#fld-vlan-static-name");

    await page.locator("#tw-fill-pod1").click();
    await expect(nameInput).toHaveValue("aci_p01_static_vlanpool");
    await expect(page.locator("#tw-preview-body")).toContainText(
      "aci_p01_static_vlanpool"
    );
    await expect(page.locator("#tw-preview-body")).not.toContainText(
      "custom_vlan_pool_name"
    );

    const panel = page.locator("#im-menu-panel .im-main");
    await expect(panel).toBeHidden();
    await page.locator("#im-menu-btn").click();
    await expect(panel).toBeVisible();

    await page.emulateMedia({ media: "print" });
    await expect(page.locator("#im-menu-btn")).toBeHidden();
    await expect(page.locator("#sec-interactive .tw-sec-body")).toBeVisible();
    await expect(page.locator("#tw-fill-pod1")).toBeHidden();

    expect(errors).toEqual([]);
  });
});