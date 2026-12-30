// A look at every land: node zones.js <page.html> <out folder> [seed] [zones, like 0,3,7] [seconds of driving in each]. Three pictures of each: on arrival, towards the sight, and after a drive.
const { chromium } = require('playwright'), fs = require('fs'), [, , page, out, seed = 8, which = '0,1,2,3,4,5,6,7', drive = 6] = process.argv;
(async () => {
	const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: +(process.env.WIDE || 960), height: (process.env.WIDE || 960) * 9 / 16 } });
	p.on('console', m => { const t = m.text(); if (!/GPU stall|GL Driver|no picture|no model|NAME:/.test(t)) console.log('page:', t.slice(0, 200)); }); p.on('pageerror', e => console.log('ERROR', e.message.slice(0, 600)));
	await p.goto(`file://${require('path').resolve(page)}?film&seed=${seed}&all`); await p.waitForFunction(() => window.film, null, { timeout: 25000 }); fs.mkdirSync(out, { recursive: true });
	const go = (s, inp) => p.evaluate(([n, i]) => { for (let k = 1; k < n; ++k) { window.film.trip.step(1 / 60, ...i); const t = window.film.trip.text(); if (t.includes('"deck"')) window.film.trip.key('One'); } window.film.step(1 / 60, i); }, [Math.round(s * 60), inp]);
	for (const z of which.split(',').map(Number)) {
		await p.evaluate(z => { window.film.trip.set(0, .15); if (z) window.film.trip.do(4, z); }, z); await go(1.5, [0, 0, 0, 0]); await p.evaluate(() => { for (let i = 0; i < 90; ++i) window.film.step(1 / 60, [1, 0, 0, 0]); }); await p.screenshot({ path: `${out}/${z}-a.jpg`, type: 'jpeg', quality: 88 });
		// Turn towards the sight and drive.
		await p.evaluate(s => { const f = window.film; for (let i = 0; i < s * 60; ++i) { const T = JSON.parse(f.trip.text()); if (T.deck) f.trip.key('One'); f.trip.step(1 / 60, 1, Math.max(-1, Math.min(1, (T.stopTurn || 0) / 40)), Math.abs(T.stopTurn || 0) < 20 && T.stopMetres > 80 ? 1 : 0, 0); if (T.stopMetres < 60 && i > 60) break; } f.step(1 / 60, [1, 0, 0, 0]); f.step(1 / 60, [1, 0, 0, 0]); }, drive); await p.evaluate(() => { for (let i = 0; i < 60; ++i) { if (window.film.trip.text().includes('"deck"')) window.film.trip.key('One'); window.film.step(1 / 60, [1, 0, 0, 0]); } });
		await p.screenshot({ path: `${out}/${z}-b.jpg`, type: 'jpeg', quality: 88 }); const T = await p.evaluate(() => JSON.parse(window.film.trip.text())); console.log(z, T.land, '|', T.stop, Math.round(T.stopMetres), 'm |', await p.evaluate(() => `${window.film.renderer.info.render.calls} calls, ${window.film.renderer.info.render.triangles} triangles`));
	}
	await b.close();
})();
