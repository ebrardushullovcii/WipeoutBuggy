// Plays the page and takes pictures: node shoot.js <page.html> <out folder> [phone|upright]
const { chromium, devices } = require('playwright'), fs = require('fs'), [, , page, out, how = ''] = process.argv;
(async () => {
	const b = await chromium.launch(), size = how === 'phone' ? { width: 844, height: 390 } : how === 'upright' ? { width: 390, height: 844 } : { width: 1280, height: 720 };
	const c = await b.newContext({ viewport: size, deviceScaleFactor: how ? 2 : 1, isMobile: !!how, hasTouch: !!how }), p = await c.newPage(); let bad = 0;
	p.on('console', m => console.log('page:', m.text().slice(0, 300))); p.on('pageerror', e => { ++bad; console.log('ERROR', e.message.slice(0, 600)); });
	await p.goto('file://' + require('path').resolve(page) + '?hold&quiet'); await p.waitForFunction(() => window.tide, null, { timeout: 20000 }); fs.mkdirSync(out, { recursive: true });
	let k = 0; const run = s => p.evaluate(s => { for (let i = 0; i < s * 60; ++i) tide.T.frame(1 / 60, 1920, 1080, 0 || (window.pp ||= 1024)); }, s);
	const go = s => p.evaluate(s => { const t = performance.now(); for (let i = 0; i < Math.max(1, s * 30); ++i) tide.step(1 / 30); return (performance.now() - t) / Math.max(1, s * 30); }, s);
	const shot = async n => { await go(0); await p.waitForFunction(() => tide.ready()); await go(0); await p.screenshot({ path: `${out}/${String(k++).padStart(2, '0')}-${n}.jpg`, type: 'jpeg', quality: 90 }); };
	const at = async (x, y) => { const [a, d] = await p.evaluate(([x, y]) => tide.glass(x, y), [x, y]); how ? await p.touchscreen.tap(a, d) : await p.mouse.click(a, d); await go(0); };
	const on = async (x, y) => at(...await p.evaluate(([x, y]) => tide.at(x, y), [x, y]));
	const press = async n => { const [x, y] = await p.evaluate(n => tide.spotOf(n), n); if (x < 0) throw Error('no button ' + n); await at(x, y); };
	const state = () => p.evaluate(() => tide.state());
	await go(.2); await shot('islands'); await press('StartTide'); await shot('board');
	await press('TideKit0'); await shot('picked'); await on(590, 670); await press('TideKit3'); await on(670, 350); await shot('built'); console.log(await state());
	await press('Send'); console.log('ms a picture:', (await go(6)).toFixed(2)); await shot('wave'); await on(590, 670); await press('BuyA'); await shot('tower'); await go(8); await shot('later'); console.log(await state());
	await b.close(); if (bad) process.exit(1);
})().catch(e => { console.log(e.message); process.exit(1); });
