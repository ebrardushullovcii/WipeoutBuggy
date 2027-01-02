// Plays whole games with the page's own buttons, fast: node play.js <page.html> <out folder> <island> <level 0 to 2> [seed]. Says how each wave went and takes pictures.
const { chromium } = require('playwright'), fs = require('fs'), [, , page, out, island = 0, level = 1, seed = 1] = process.argv;
(async () => {
	const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1280, height: 720 } }); p.on('pageerror', e => { console.log('ERROR', e.message); }); p.on('console', m => console.log(m.text()));
	await p.goto('file://' + require('path').resolve(page) + '?hold&quiet'); await p.waitForFunction(() => window.tide); fs.mkdirSync(out, { recursive: true });
	const shot = async n => { await p.waitForFunction(() => tide.ready()); await p.evaluate(() => tide.step(0)); return p.screenshot({ path: `${out}/${n}.jpg`, type: 'jpeg', quality: 88 }); };
	await p.evaluate(([island, level, seed]) => {
		const T = tide.T; let r = seed * 7919 >>> 0; const dice = n => (r = Math.imul(r ^ r >>> 15, 0x2c1b3c6d) + 0x9e3779b9 >>> 0) % n;
		const has = n => tide.spotOf(n)[0] >= 0, press = n => { if (!has(n)) return false; T.click(...tide.spotOf(n)); tide.step(1 / 60); return true; };
		T.change(0, 1); tide.step(1 / 60); for (let i = 0; i < 6 && !has('Island' + island); ++i) press('ShelfNext'); press('Island' + island); press('Level' + level); press('StartTide'); press('Fast'); press('Fast');
		const leaf = n => { press('Clear'); for (let i = 0; i < 3 && !has(n === 0 ? 'TideKit0' : n === 1 ? 'TideKit8' : 'Hero0'); ++i) press('More'); };
		const spots = [], KITS = [0, 3, 1, 7, 5, 2, 6, 11, 4, 12, 13]; let placed = 0;
		/** One thing a player might do between waves or during one. */
		window.shop = () => {
			const s = tide.state(), many = s.towers; if (s.coins < 65) return;
			if (!window.hired && s.wave > 3 && s.coins > 310) { leaf(2); press('Hero' + dice(3)); for (let i = 0; i < 40 && tide.state().towers === many; ++i) { T.click(...tide.at(150 + dice(1180), 190 + dice(650))); tide.step(1 / 60); if (tide.state().selected >= 0) { leaf(2); press('Hero' + dice(3)); } } window.hired = tide.state().towers > many; leaf(0); return; }
			if (dice(10) < (many < 5 ? 9 : 4)) { const kit = KITS[many < 4 ? many : dice(KITS.length)], page = kit > 7 ? 1 : 0; leaf(page);
				press('TideKit' + kit); for (let i = 0; i < 25 && tide.state().towers === many; ++i) { const x = 150 + dice(1180), y = 190 + dice(700); T.click(...tide.at(x, y)); tide.step(1 / 60); if (tide.state().towers > many) { spots.push([x, y]); ++placed; break; } if (tide.state().selected >= 0) { leaf(page); press('TideKit' + kit); } } }
			else if (spots.length) { T.click(...tide.at(...spots[dice(spots.length)])); tide.step(1 / 60); if (!press(dice(2) ? 'BuyA' : 'BuyB')) return; press('Clear'); }
		};
		window.wave = () => { const s = tide.state(); for (let i = 0; i < 60 && tide.state().coins > 65; ++i) shop(); press('Send'); let t = 0; while (tide.state().state === 1 && t++ < 60 * 200) { T.frame(1 / 60, 1920, 1080, 1024); if (t % 240 === 0) { for (let i = 0; i < 9; ++i) if (has('Ability' + i)) press('Ability' + i); press('Horn'); tide.step(1 / 60); shop(); } } tide.step(1 / 60); return { ...tide.state(), was: s.life, seconds: Math.round(t / 60) }; };
	}, [+island, +level, +seed]);
	let last; const t0 = Date.now();
	for (let w = 1; w <= 45; ++w) { last = await p.evaluate(() => wave()); if (w % 5 === 0 || last.state > 1) { console.log(`wave ${last.wave}: life ${last.was} to ${last.life}, ${last.coins} XP, ${last.towers} towers, ${last.popped} popped, ${last.seconds} s at 3x`); await shot(`wave${String(w).padStart(2, '0')}`); } if (last.state > 1) break; if (last.state === 1) { console.log('STUCK in wave ' + last.wave + '\n' + await p.evaluate(() => tide.T.pack())); break; } }
	console.log(last.state === 2 ? 'WON' : last.state === 3 ? 'LOST' : 'state ' + last.state, 'in', Math.round((Date.now() - t0) / 1000), 's');
	if (last.state === 2) { await p.evaluate(() => { for (let i = 0; i < 90; ++i) tide.step(1 / 60); }); await p.evaluate(() => { const [x, y] = tide.spotOf('Endless'); tide.T.click(x, y); tide.step(1 / 60); }); last = await p.evaluate(() => wave()); console.log('endless, wave', last.wave, 'life', last.life, 'state', last.state); }
	await b.close();
})().catch(e => { console.log(e.message); process.exit(1); });
