// Pictures of every island, and of the picker: node look.js <page.html> <out folder>
const { chromium } = require('playwright'), fs = require('fs'), [, , page, out] = process.argv;
(async () => {
	const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1280, height: 720 } }); p.on('pageerror', e => console.log('ERROR', e.message)); p.on('console', m => console.log(m.text()));
	await p.goto('file://' + require('path').resolve(page) + '?hold&quiet'); await p.waitForFunction(() => window.tide); fs.mkdirSync(out, { recursive: true });
	const go = n => p.evaluate(n => { for (let i = 0; i < n; ++i) tide.step(1 / 30); }, n), press = async n => { await p.evaluate(n => { const [x, y] = tide.spotOf(n); if (x < 0) throw Error('no button ' + n); tide.T.click(x, y); }, n); await go(1); }, shot = async n => { await p.waitForFunction(() => tide.ready()); await p.evaluate(() => tide.step(0)); return p.screenshot({ path: `${out}/${n}.jpg`, type: 'jpeg', quality: 88 }); };
	await p.evaluate(() => tide.T.change(0, 1)); await go(1); await shot('page0'); await press('ShelfNext'); await shot('page1'); await press('ShelfBack');
	for (let i = 0; i < 12; ++i) { if (i === 6) await press('ShelfNext'); await press('Island' + i); await press('StartTide'); await press('Send'); await go(240); await shot('island' + String(i).padStart(2, '0')); await press('LeaveTide'); await press('Yes'); }
	await b.close();
})().catch(e => { console.log(e.message); process.exit(1); });
