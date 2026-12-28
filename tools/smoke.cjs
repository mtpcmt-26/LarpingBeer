// SPDX-License-Identifier: MIT
// Exercise the real Windows WebView2 launcher without selecting or launching a game.
'use strict';
const assert = require('node:assert/strict');
const { chromium } = require(process.env.LB_PLAYWRIGHT);

async function main() {
  let browser;
  const deadline = Date.now() + 90000;
  while (!browser && Date.now() < deadline) {
    try { browser = await chromium.connectOverCDP('http://127.0.0.1:9222', { timeout: 3000 }); }
    catch { await new Promise(resolve => setTimeout(resolve, 1000)); }
  }
  assert.ok(browser, 'WebView2 debugging endpoint did not start');
  try {
    let page;
    while (!page && Date.now() < deadline) {
      page = browser.contexts().flatMap(c => c.pages()).find(p => p.url() !== 'about:blank');
      if (!page) await new Promise(resolve => setTimeout(resolve, 500));
    }
    assert.ok(page, 'Launcher WebView did not appear');
    console.log('WebView URL', page.url());
    const errors = [];
    page.on('pageerror', error => errors.push(String(error)));
    try { await page.waitForSelector('#nav .lb-navigation', { timeout: 45000 }); }
    catch (error) {
      console.error('Page state', (await page.locator('body').innerText().catch(() => '')).slice(0, 2000), errors);
      throw error;
    }
    assert.match(await page.locator('.vs-mark').innerText(), /LarpingBeer/);
    await page.waitForSelector('#main .vs-home', { timeout: 30000 });
    for (const destination of ['settings', 'versions', 'diag', 'play']) {
      const link = page.locator('#nav [data-page="' + destination + '"]');
      assert.equal(await link.count(), 1, destination + ' is missing');
      const previous = await page.locator('#main .page').elementHandle();
      await link.click({ timeout: 30000 });
      await page.waitForFunction(old => !old.isConnected, previous, { timeout: 45000 });
      await page.waitForFunction(p => document.documentElement.dataset.vsPage === p,
        destination, { timeout: 30000 });
      assert.equal(await link.getAttribute('aria-current'), 'page');
      const content = page.locator(destination === 'play' ? '#main .vs-home' : '#main .g-inner');
      assert.equal(await content.count(), 1, destination + ' did not render');
      assert.ok((await content.innerText()).trim().length > 0, destination + ' is empty');
      await previous.dispose();
      console.log('Rendered', destination);
    }
    assert.deepEqual(errors, [], 'Unexpected frontend exceptions');
    console.log('WebView2 navigation smoke test passed');
  } finally {
    await browser.close();
  }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
