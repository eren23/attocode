import { readFileSync } from "node:fs";
import { expect, test, type Page } from "@playwright/test";

const fixtures = JSON.parse(readFileSync(new URL("./.fixtures/api-keys.json", import.meta.url), "utf8"));
const orgId = "00000000-0000-4000-8000-000000000001";
const endpoint = `/api/v1/orgs/${orgId}/api-keys`;
const unexpectedRequests = new WeakMap<Page, string[]>();

test.afterEach(async ({ page }) => {
  expect(unexpectedRequests.get(page) ?? [], "No unexpected API request").toEqual([]);
});

async function openKeys(page: Page) {
  const posts: { name: string; scopes: string[] }[] = [];
  const deletes: string[] = [];
  let listed = structuredClone(fixtures.listed);
  const unexpected: string[] = [];
  unexpectedRequests.set(page, unexpected);
  await page.addInitScript(() => localStorage.setItem("aci_access_token", "synthetic-browser-session"));
  await page.route("**/api/**", async (route) => {
    const request = route.request();
    const path = new URL(request.url()).pathname;
    if (path === endpoint) {
      if (request.method() === "POST") {
        posts.push(request.postDataJSON());
        await route.fulfill({ json: fixtures.created });
      } else {
        await route.fulfill({ json: listed });
      }
    } else if (path === `${endpoint}/${fixtures.listed.keys[0].id}` && request.method() === "DELETE") {
      deletes.push(path);
      listed = { ...listed, keys: [], total: 0 };
      await route.fulfill({ json: { detail: "API key revoked" } });
    } else if (path === "/api/v1/auth/providers") {
      await route.fulfill({ json: { providers: [], registration_enabled: false } });
    } else if (path === "/api/v1/auth/me") {
      await route.fulfill({ json: { id: "fixture-user", name: "Fixture User", email: "fixture@example.invalid", avatar_url: null } });
    } else if (path === `/api/v1/orgs/${orgId}`) {
      await route.fulfill({ json: { id: orgId, name: "Fixture organization", slug: "fixture", role: "owner" } });
    } else if (path === `/api/v1/orgs/${orgId}/members`) {
      await route.fulfill({ json: { members: [], total: 0 } });
    } else {
      unexpected.push(`${request.method()} ${path}`);
      await route.abort();
    }
  });
  await page.goto(`/orgs/${orgId}/settings`);
  await page.getByRole("tab", { name: "API Keys", exact: true }).click();
  await expect(page.getByRole("cell", { name: "browser fixture", exact: true })).toBeVisible();
  return { posts, deletes };
}

async function createKey(page: Page, knowledgeWrite = false) {
  await page.getByRole("button", { name: "Create Key", exact: true }).click();
  await page.getByPlaceholder("Key name").fill("new browser key");
  if (knowledgeWrite) await page.getByRole("checkbox").check();
  await page.getByRole("button", { name: "Create", exact: true }).click();
}

test("new API key is displayed and copied", async ({ page }) => {
  await openKeys(page);
  await createKey(page);
  const key = page.locator("code");
  await expect(key, "REGRESSION: newly created API key is visible").toHaveText(fixtures.created.plaintext_key);
  await key.locator("..").getByRole("button").click();
  await expect.poll(() => page.evaluate(() => navigator.clipboard.readText())).toBe(fixtures.created.plaintext_key);
  const storage = await page.evaluate(() => JSON.stringify({ local: { ...localStorage }, session: { ...sessionStorage } }));
  expect(storage).not.toContain(fixtures.created.plaintext_key);
  await page.reload();
  await page.getByRole("tab", { name: "API Keys", exact: true }).click();
  await expect(page.getByRole("cell", { name: "browser fixture", exact: true })).toBeVisible();
  await expect(page.locator("code")).toHaveCount(0);
  await expect(page.getByText(fixtures.created.plaintext_key, { exact: true })).toHaveCount(0);
});

test("read scope is the creation default", async ({ page }) => {
  const { posts } = await openKeys(page);
  await createKey(page);
  await expect.poll(() => posts).toEqual([{ name: "new browser key", scopes: ["intelligence:read"] }]);
});

test("knowledge write requires the explicit checkbox", async ({ page }) => {
  const { posts } = await openKeys(page);
  await createKey(page, true);
  await expect.poll(() => posts).toEqual([{ name: "new browser key", scopes: ["intelligence:read", "intelligence:write"] }]);
});

test("revoking a listed key removes its row", async ({ page }) => {
  const { deletes } = await openKeys(page);
  const row = page.getByRole("row").filter({ has: page.getByRole("cell", { name: "browser fixture", exact: true }) });
  await row.getByRole("button").click();
  await expect(row).toHaveCount(0);
  expect(deletes).toEqual([`${endpoint}/${fixtures.listed.keys[0].id}`]);
  await expect(page.locator("code")).toHaveCount(0);
});
