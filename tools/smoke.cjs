// SPDX-License-Identifier: MIT
// Exercise the real Windows WebView2 launcher without selecting or launching a game.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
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
    await page.waitForSelector('#navigation [data-page="Home"]', { timeout: 45000 });
    await page.waitForSelector('#content .hero, #content .setup-workspace', { timeout: 45000 });
    await page.waitForSelector('#content[aria-busy="false"]', { timeout: 45000 });
    assert.match(await page.locator('#title').innerText(), /Home/);
    const metrics = await page.evaluate(() => {
      const nav=performance.getEntriesByType('navigation')[0];
      return {domInteractiveMs:nav?.domInteractive ?? null, loadMs:nav?.loadEventEnd ?? null};
    });
    const navigationMs=[];
    for (let i=0;i<10;i++) {
      const target=i%2===0?'Engines':'Home';
      const start=Date.now();
      await page.locator('#navigation [data-page="'+target+'"]').click();
      await page.waitForFunction(name=>document.getElementById('title').textContent===name,target);
      navigationMs.push(Date.now()-start);
    }
    metrics.navigationAutomationMs=navigationMs;
    const cdp=await page.context().newCDPSession(page);
    try {
      await cdp.send('Performance.enable');
      const read=async()=>Object.fromEntries((await cdp.send('Performance.getMetrics')).metrics.map(x=>[x.name,x.value]));
      const before=await read();
      await new Promise(resolve=>setTimeout(resolve,3000));
      const after=await read();
      metrics.idleSample={seconds:3,taskSeconds:after.TaskDuration-before.TaskDuration,
        scriptSeconds:after.ScriptDuration-before.ScriptDuration,jsHeapBytes:after.JSHeapUsedSize};
    } catch(e) { metrics.idleSampleUnavailable=String(e); }
    finally { await cdp.detach(); }
    console.log('LB launcher metrics '+JSON.stringify(metrics));
    if (process.env.LB_SMOKE_ARTIFACTS) {
      fs.mkdirSync(process.env.LB_SMOKE_ARTIFACTS,{recursive:true});
      fs.writeFileSync(path.join(process.env.LB_SMOKE_ARTIFACTS,'launcher-metrics.json'),JSON.stringify(metrics,null,2));
    }
    await page.locator('#navigation [data-page="Engines"]').click();
    assert.match(await page.locator('#content').innerText(), /Engine library/);
    await page.locator('#navigation [data-page="Home"]').click();
    await page.waitForFunction(()=>LBState.get().page==='Home'&&!LBState.get().busy);
    // Exercise the real packaged installer against an isolated synthetic folder.
    // The fixture executable is never run and contains no game data.
    assert.ok(process.env.LB_SMOKE_GAME, 'Synthetic game fixture is required');
    const setup=await page.evaluate(async folder=>{
      const invoke=window.__TAURI__.core.invoke;
      const status=await invoke('bundled_status');
      const inspection=await invoke('inspect_game',{path:folder});
      await invoke('set_game',{path:inspection.path});
      const engines=await invoke('bundled_install');
      const boot=await invoke('boot',{again:false});
      window.LBState.set({boot,engines});
      return {status,gameOk:boot.game_ok,engines,
        installed:boot.engines.map(i=>({source:i.source,missing:i.missing}))};
    },process.env.LB_SMOKE_GAME);
    assert.equal(setup.status.available,true);
    assert.equal(setup.status.cpu_ok,true);
    assert.equal(setup.status.writable,true);
    assert.equal(setup.gameOk,true);
    assert.equal(setup.engines.classic.installed,true);
    assert.ok(setup.installed.some(i=>i.source==='bundled'&&!i.missing.length));
    assert.ok(await page.getByRole('button',{name:'Launch game'}).isEnabled());
    console.log('Packaged engine installed and detected in isolated test data.');
    await page.goto(new URL('workspace.html', page.url()).href);
    const errors = [];
    page.on('pageerror', error => errors.push(String(error)));
    try { await page.waitForSelector('#nav .lb-navigation', { timeout: 45000 }); }
    catch (error) {
      console.error('Page state', (await page.locator('body').innerText().catch(() => '')).slice(0, 2000), errors);
      throw error;
    }
    assert.match(await page.locator('.vs-mark').innerText(), /LarpingBeer/);
    await page.waitForSelector('#main .vs-home', { timeout: 30000 });

    async function evidence(name) {
      if (!process.env.LB_SMOKE_ARTIFACTS) return;
      fs.mkdirSync(process.env.LB_SMOKE_ARTIFACTS, { recursive: true });
      await page.screenshot({ path: path.join(process.env.LB_SMOKE_ARTIFACTS, name + '.png'), animations: 'disabled' });
    }
    async function transition(button) {
      const previous = await page.locator('#main .page').elementHandle();
      assert.ok(previous, 'Current page is missing');
      await button.click({ timeout: 30000 });
      await page.waitForFunction(old => !old.isConnected, previous, { timeout: 45000 });
      await previous.dispose();
    }
    await evidence('play');
    for (const [section, destination] of [
      ['nav_settings', 'settings'],
      ['more_library', 'versions'], ['more_tools', 'diag'],
      ['more_tools', 'pc'], ['nav_play', 'play']
    ]) {
      const group = page.locator('#nav [data-section="' + section + '"]');
      assert.equal(await group.count(), 1, section + ' is missing');
      if (await group.getAttribute('aria-pressed') !== 'true') await transition(group);
      const link = page.locator('#nav [data-page="' + destination + '"]');
      await link.waitFor({ timeout: 30000 });
      if (await link.getAttribute('aria-current') !== 'page') await transition(link);
      await page.waitForFunction(p => document.documentElement.dataset.vsPage === p,
        destination, { timeout: 30000 });
      assert.equal(await link.getAttribute('aria-current'), 'page');
      const content = page.locator(destination === 'play' ? '#main .vs-home' : '#main .g-inner');
      await content.waitFor({ timeout: 30000 });
      assert.ok((await content.innerText()).trim().length > 0, destination + ' is empty');
      await page.waitForFunction(() => {
        const page = document.querySelector('#main .page');
        return page && getComputedStyle(page).opacity === '1' && page.getBoundingClientRect().height > 0;
      }, null, { timeout: 10000 });
      const navBox = await page.locator('#nav').boundingBox();
      const paneBox = await page.locator('#pane').boundingBox();
      assert.ok(navBox && paneBox && paneBox.y >= navBox.y + navBox.height - 1,
        'Navigation overlaps the content pane');
      if (destination === 'versions') {
        assert.ok((await content.innerText()).includes('LARPINGBEER CLASSIC'), 'Classic branding is missing');
        assert.ok((await content.innerText()).includes('SUSPECT NATIVE'), 'Native attribution is missing');
      }
      if (destination === 'settings' || destination === 'versions') await evidence(destination);
      console.log('Rendered', destination);
    }
    assert.deepEqual(errors, [], 'Unexpected frontend exceptions');
    console.log('WebView2 navigation smoke test passed');
  } finally {
    await browser.close();
  }
}
main().catch(error => { console.error(error); process.exitCode = 1; });
