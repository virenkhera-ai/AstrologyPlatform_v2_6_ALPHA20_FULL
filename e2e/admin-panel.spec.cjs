const { chromium } = require('playwright');
const assert = require('node:assert/strict');

(async () => {
  const baseURL = process.env.E2E_BASE_URL || 'http://127.0.0.1:8000';
  const email = process.env.ADMIN_BOOTSTRAP_EMAIL;
  const password = process.env.ADMIN_BOOTSTRAP_PASSWORD;
  if (!email || !password) throw new Error('E2E admin bootstrap credentials are required');

  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage();
  const pageErrors = [];
  page.on('pageerror', error => pageErrors.push(error.message));

  try {
    const response = await page.goto(`${baseURL}/admin`, { waitUntil: 'networkidle' });
    assert.equal(response.status(), 200, 'Admin page should load');
    await page.locator('#login').waitFor({ state: 'visible' });
    await page.locator('#email').fill(email);
    await page.locator('#password').fill('definitely-wrong-password');
    await page.locator('#loginForm button[type="submit"], #loginForm button').click();
    await page.locator('#loginError').waitFor();
    await page.waitForFunction(() => document.querySelector('#loginError').textContent.length > 0);
    assert.match(await page.locator('#loginError').innerText(), /Invalid admin credentials/i);

    await page.locator('#email').fill(email);
    await page.locator('#password').fill(password);
    await page.locator('#loginForm button').click();
    await page.locator('#app').waitFor({ state: 'visible' });
    await page.locator('#pageTitle').getByText('Overview').waitFor();
    await page.locator('#content .grid').first().waitFor();

    await page.locator('nav button[data-page="customers"]').click();
    await page.locator('#pageTitle').getByText('Customers').waitFor();
    await page.locator('#content').waitFor();

    await page.locator('nav button[data-page="plans"]').click();
    await page.locator('#pageTitle').getByText('Plans').waitFor();

    await page.locator('#logout').click();
    await page.locator('#login').waitFor({ state: 'visible' });
    assert.equal(await page.locator('#app').isVisible(), false, 'App shell should hide after logout');
    assert.deepEqual(pageErrors, [], `Browser page errors: ${pageErrors.join('; ')}`);
    console.log('PASS: Admin page, invalid login, valid login, dashboard, Customers, Plans, logout');
  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exit(1);
});
