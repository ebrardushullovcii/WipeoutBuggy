// Pictures and films of the page: node shoot.js <page.html> <out folder> <seed> <seconds> <pictures every n seconds, or fps for a film> [film] [more of the address]
const { chromium } = require('playwright'), fs = require('fs'), [, , page, out, seed, seconds, every, film, more = ''] = process.argv;
(async () => {
	const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 1280, height: 720 } });
	p.on('console', m => { const t = m.text(); if (!/GPU stall|GL Driver/.test(t)) console.log('page:', t.slice(0, 300)); }); p.on('pageerror', e => console.log('ERROR', e.message.slice(0, 600)));
	await p.goto(`file://${require('path').resolve(page)}?film&auto&seed=${seed}${more}`); await p.waitForFunction(() => window.film, null, { timeout: 25000 });
	fs.mkdirSync(out, { recursive: true }); const step = 1 / 60, n = Math.round(seconds * 60), gap = film === 'film' ? Math.round(60 / every) : Math.round(every * 60); let k = 0;
	const from = Math.round((process.env.FROM || 0) * 60 / gap) * gap; k = from / gap; // FROM=30: the same drive, pictures only from second 30
	for (let j = 0; j < from; j += 600) await p.evaluate(([m, s]) => { for (let q = 0; q < m; ++q) window.film.trip.step(s, 0, 0, 0, 0); }, [Math.min(600, from - j), step]);
	for (let i = from; i < n; i += gap) {
		const ms = await p.evaluate(([g, s]) => { const t = performance.now(); let ok = true; for (let j = 1; j < g && ok; ++j) ok = window.film.trip.step(s, 0, 0, 0, 0); window.film.step(s); return performance.now() - t; }, [gap, step]);
		await p.screenshot({ path: `${out}/${String(k++).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 88 }); if (film !== 'film') console.log(((i + gap) / 60).toFixed(1), 's', ms.toFixed(0), 'ms', await p.evaluate(() => { const T = window.film.text(); return `level ${T.level} kills ${T.kills} alive ${T.alive} ${T.has}`; }));
	}
	console.log('things:', await p.evaluate(() => window.film.counts())); await b.close();
})();
