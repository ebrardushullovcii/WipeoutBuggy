// Draws the tower defense on a canvas. The game runs in tide.wasm and is the real one: rules, board, buttons. This only draws what it says and hands it fingers and keys.
const Q = new URLSearchParams(location.search), $ = id => document.getElementById(id), canvas = $('view'), g = canvas.getContext('2d', { alpha: false });
const FACES = ['Sign', 'Barlow7', 'Barlow8', 'Barlow9'], META = JSON.parse(new TextDecoder().decode(await window.FILES('meta.json')));
await Promise.all(FACES.map(async (f, i) => { const face = new FontFace(f, await window.FILES(f + '.woff2')); await face.load(); document.fonts.add(face); }));

// ---- pictures: all in a few sheets
const sheets = await Promise.all(META.sheets.map(async n => createImageBitmap(new Blob([await window.FILES(n)], { type: 'image/webp' }))));
const soft = {}, tinted = new Map(), isles = new Map(); let lastIsle = null;
/** The islands are big, so only the last few stay unpacked. Until one is ready the one before stays. */
function isle(name) {
	const have = isles.get(name); if (have) { isles.delete(name); isles.set(name, have); if (have.pic) lastIsle = have.pic; return have.pic || lastIsle; }
	if (!META.isles.includes(name)) return lastIsle; const it = { pic: null }; isles.set(name, it);
	window.FILES(name + '.webp').then(b => createImageBitmap(new Blob([b], { type: 'image/webp' }))).then(p => { it.pic = p; });
	for (const [n, o] of isles) if (isles.size > 4 && o.pic && o.pic !== lastIsle) { o.pic.close(); isles.delete(n); } return lastIsle;
}
/** A picture as [sheet, x, y, w, h], and what it measures in the game. */
const art = n => META.art[n];
function blurred(name) {
	if (soft[name]) return soft[name];
	const [s, x, y, w, h] = art(name), c = document.createElement('canvas'); c.width = 96; c.height = 54; const q = c.getContext('2d'); q.imageSmoothingQuality = 'high'; q.drawImage(sheets[s], x, y, w, h, 0, 0, 96, 54);
	const d = document.createElement('canvas'); d.width = 480; d.height = 270; const e = d.getContext('2d'); e.imageSmoothingQuality = 'high'; e.drawImage(c, 0, 0, 480, 270); return soft[name] = d;
}
function dyed(id, name, r, gg, b) {
	const key = id * 4096 + (r * 15 | 0) * 256 + (gg * 15 | 0) * 16 + (b * 15 | 0); let c = tinted.get(key); if (c) return c;
	const [s, x, y, w, h] = art(name); c = document.createElement('canvas'); c.width = w; c.height = h; const q = c.getContext('2d'); q.drawImage(sheets[s], x, y, w, h, 0, 0, w, h);
	q.globalCompositeOperation = 'multiply'; q.fillStyle = `rgb(${r * 255},${gg * 255},${b * 255})`; q.fillRect(0, 0, w, h); q.globalCompositeOperation = 'destination-in'; q.drawImage(sheets[s], x, y, w, h, 0, 0, w, h);
	if (tinted.size > 400) tinted.clear(); tinted.set(key, c); return c;
}

// ---- sound
let audio = null, loud = !Q.has('quiet'); const clips = {};
async function wake() {
	if (audio || !loud) return; audio = new (window.AudioContext || window.webkitAudioContext)();
	for (const n of META.sounds) window.FILES(n + '.mp3').then(b => audio.decodeAudioData(b)).then(b => { clips[n] = b; }).catch(() => {});
}
const lastPlayed = {};
function sound(n, volume = .6) {
	const b = clips[n]; if (!b || !audio) return; const t = audio.currentTime; if (t - (lastPlayed[n] || -1) < .05) return; lastPlayed[n] = t;
	const s = audio.createBufferSource(), v = audio.createGain(); s.buffer = b; v.gain.value = volume; s.connect(v).connect(audio.destination); s.start();
}

/** The music: calm, battle and boss, always side by side, each as loud as the game wants. The page has the battle's quiet and full parts as two mixes. */
const BAND = [], WANT = [0, 0, 0, 0, 0, 0], MIX = [w => w[0], w => w[1], w => w[3], w => w[5]];
function band(part, v) {
	WANT[part] = v; if (part !== 5 || !audio || !META.tunes || !META.tunes.every(n => clips[n])) return;
	if (!BAND.length) { const t = audio.currentTime + .1; for (const n of META.tunes) { const s = audio.createBufferSource(), v = audio.createGain(); s.buffer = clips[n]; s.loop = true; s.loopStart = .05; s.loopEnd = 72.05; v.gain.value = 0; s.connect(v).connect(audio.destination); s.start(t, .05); BAND.push(v.gain); } }
	BAND.forEach((g, i) => { g.value = MIX[i](WANT) * .5; });
}

// ---- the game
const words = [], fontOf = (f, px) => `${px}px ${FACES[f]}`, store = k => { try { return localStorage.getItem('tide-' + k); } catch { return null; } };
let kept = {};
const M = await window.Tide({
	wasmBinary: await window.FILES('tide.wasm'), print: t => console.log(t), printErr: t => console.log(t),
	word: (i, t) => { words[i] = t; }, measure: (i, f, px, gap) => { g.font = fontOf(f, 100); return (g.measureText(words[i]).width + words[i].length * gap * .1) * px / 100; },
	picture: n => { const a = art(n.replace('~soft', '')); if (!a) console.log('no picture', n); return a && [a[5], a[6]]; },
	pic: n => META.pics[n], isle: n => META.isles.includes(n), sound, band, keep: (n, t) => { kept[n] = t; try { localStorage.setItem('tide-' + n, t); } catch {} return true; }, kept: n => kept[n] || store(n) || '',
});
const c = (n, r, a) => M.cwrap('tide_' + n, r, a), num = 'number', str = 'string';
const T = { open: c('open', null, []), frame: c('frame', num, [num, num, num, num]), touch: c('touch', null, [num]), key: c('key', null, [str]), move: c('move', null, [num, num]), click: c('click', null, [num, num]), up: c('up', null, [num, num]), under: c('under', str, [num, num]), spot: c('spot', null, [str, num]), state: c('state', str, []), pack: c('pack', str, []), lines: c('lines', num, []), line: c('line', str, [num]), change: c('change', null, [num, num]), put: c('put', null, [num, num]), panel: c('panel', null, [num]), place: c('place', null, [num, num, num]) };
const pN = M._malloc(16);

// ---- the window. Upright phones get the picture turned, so nobody has to unlock anything.
let W = 1920, H = 1080, K = 1, turned = false, ratio = 1, wide = 0, high = 0;
function fit() {
	wide = innerWidth; high = innerHeight; turned = high > wide * 1.05 && matchMedia('(pointer: coarse)').matches; document.body.classList.toggle('turned', turned); ratio = Math.min(devicePixelRatio || 1, 2);
	canvas.width = Math.round(wide * ratio); canvas.height = Math.round(high * ratio); canvas.style.width = wide + 'px'; canvas.style.height = high + 'px';
	const a = turned ? high : wide, b = turned ? wide : high; K = Math.min(a / 1920, b / 1080); W = a / K; H = b / K;
}
addEventListener('resize', fit); fit();
/** From a place on the glass to one in the game. */
const spot = (x, y) => { if (turned) [x, y] = [y, wide - x]; return [x / K, (y / K) - (H - 1080) / 2]; };

function roundRect(x, y, w, h, r) { if (r < .5) { g.fillRect(x, y, w, h); return; } g.beginPath(); if (w === h && r >= w / 2 - .01) g.arc(x + r, y + r, r, 0, 7); else g.roundRect(x, y, w, h, r); g.fill(); }
const CUT = .26;
function plate(name, x, y, w, h, alpha) {
	const [s, ax, ay, aw, ah, fw, fh] = art(name), k = aw / fw, cw = fw / 2 * CUT, ch = fh / 2 * CUT; g.globalAlpha = alpha; x -= 26; y -= 26; w += 52; h += 53; const low = h < 183, slim = w < 182;
	const X = [0, cw, w - cw, w], Y = [0, ch, h - ch, h], U = [0, CUT, 1 - CUT, 1];
	for (let i = 0; i < 9; ++i) { const a = i % 3, b = i / 3 | 0; let u0 = U[a], u1 = U[a + 1], v0 = U[b], v1 = U[b + 1]; if (slim && a === 1) { u0 = .495; u1 = .505; } if (low && b === 1) { v0 = .495; v1 = .505; }
		const dw = X[a + 1] - X[a], dh = Y[b + 1] - Y[b]; if (dw > 0 && dh > 0) g.drawImage(sheets[s], ax + u0 * aw, ay + v0 * ah, (u1 - u0) * aw, (v1 - v0) * ah, x + X[a] - .3, y + Y[b] - .3, dw + .6, dh + .6); }
	g.globalAlpha = 1;
}
function draw(at, n) {
	const D = M.HEAPF32.subarray(at >> 2, (at >> 2) + n), s = K * ratio, oy = (H - 1080) / 2 * s;
	const base = turned ? [0, s, -s, 0, canvas.width - oy, 0] : [s, 0, 0, s, 0, oy];
	g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#1d3349'; g.fillRect(0, 0, canvas.width, canvas.height); g.lineCap = 'butt'; g.lineJoin = 'round'; g.imageSmoothingQuality = 'medium';
	const col = i => { g.globalAlpha = D[i + 3]; return `rgb(${D[i]},${D[i + 1]},${D[i + 2]})`; };
	for (let i = 0; i < n;) switch (D[i]) {
		case 0: g.setTransform(...base); g.transform(D[i + 1], D[i + 2], D[i + 3], D[i + 4], D[i + 5], D[i + 6]); i += 7; break;
		case 1: g.fillStyle = col(i + 6); roundRect(D[i + 1], D[i + 2], D[i + 3], D[i + 4], D[i + 5]); g.globalAlpha = 1; i += 10; break;
		case 2: {
			const id = D[i + 1], name = words[id], x = D[i + 2], y = D[i + 3], w = D[i + 4], h = D[i + 5], turn = D[i + 6], r = D[i + 7], q = D[i + 8], b = D[i + 9]; g.globalAlpha = D[i + 10]; i += 11;
			if (name.startsWith('isle')) { const p = isle(name); if (p) { if (y > 0) { const sy = Math.min(p.height, Math.ceil(y * p.height / h)); g.save(); g.translate(0, y); g.scale(1, -1); g.drawImage(p, 0, 0, p.width, sy, x, 0, w, y + 1); g.restore(); } if (x > 0) { const sx = Math.min(p.width, Math.ceil(x * p.width / w)), rx = W - (x + w); g.save(); g.translate(x, 0); g.scale(-1, 1); g.drawImage(p, 0, 0, sx, p.height, 0, y, x + 1, h); g.restore(); if (rx > 0) { g.save(); g.translate(x + w, 0); g.scale(-1, 1); g.drawImage(p, p.width - sx, 0, sx, p.height, -rx - 1, y, rx + 1, h); g.restore(); } } g.drawImage(p, x, y, w, h); } g.globalAlpha = 1; break; }
			if (name.endsWith('~soft')) { g.drawImage(blurred(name.slice(0, -5)), x, y, w, h); g.globalAlpha = 1; break; }
			const a = art(name); if (!a) { g.globalAlpha = 1; break; }
			if (turn) { g.save(); g.translate(x + w / 2, y + h / 2); g.rotate(turn); g.translate(-x - w / 2, -y - h / 2); }
			if (r < .99 || q < .99 || b < .99) g.drawImage(dyed(id, name, Math.min(r, 1), Math.min(q, 1), Math.min(b, 1)), x, y, w, h);
			else { g.drawImage(sheets[a[0]], a[1], a[2], a[3], a[4], x, y, w, h); if (r > 1.01) { g.globalCompositeOperation = 'lighter'; g.globalAlpha *= Math.min(1, (r - 1) * .6); g.drawImage(sheets[a[0]], a[1], a[2], a[3], a[4], x, y, w, h); g.globalCompositeOperation = 'source-over'; } }
			if (turn) g.restore(); g.globalAlpha = 1; break;
		}
		case 3: {
			const t = words[D[i + 1]], x = D[i + 2], f = D[i + 4], px = D[i + 5], line = D[i + 6], y = D[i + 3] + META.up[f] * px; g.font = fontOf(f, px); if ('letterSpacing' in g) g.letterSpacing = D[i + 7] ? px * .035 + 'px' : '0px'; const paint = col(i + 8);
			if (line > 0) { g.strokeStyle = '#0e1b28'; g.lineWidth = line * 2; g.strokeText(t, x, y); } g.fillStyle = paint; g.fillText(t, x, y); g.globalAlpha = 1; i += 12; break;
		}
		case 4: { const k = D[i + 1]; g.fillStyle = col(i + 2); g.beginPath(); for (let j = 0; j < k; ++j) g.lineTo(D[i + 6 + j * 2], D[i + 7 + j * 2]); g.fill(); g.globalAlpha = 1; i += 6 + k * 2; break; }
		case 5: { const k = D[i + 1]; g.lineWidth = D[i + 2]; g.strokeStyle = col(i + 3); g.beginPath(); for (let j = 0; j < k; ++j) g.lineTo(D[i + 7 + j * 2], D[i + 8 + j * 2]); g.stroke(); g.globalAlpha = 1; i += 7 + k * 2; break; }
		case 7: { // a part of a picture, as large as its box; darker with less of the last but one
			const a = art(words[D[i + 1]]), x = D[i + 2], y = D[i + 3], w = D[i + 4], h = D[i + 5]; if (a) { g.globalAlpha = Math.min(1, D[i + 11]); g.drawImage(sheets[a[0]], a[1] + D[i + 6] * a[3], a[2] + D[i + 7] * a[4], D[i + 8] * a[3], D[i + 9] * a[4], x, y, w, h);
				if (D[i + 10] < .99) { g.globalAlpha *= 1 - D[i + 10]; g.fillStyle = '#0e1b28'; g.fillRect(x, y, w, h); } g.globalAlpha = 1; } i += 12; break; }
		case 8: { // everything so far gets soft: once very small and back
			const c = draw.tiny ??= document.createElement('canvas'), q = c.getContext('2d'); c.width = Math.max(1, canvas.width / 24 | 0); c.height = Math.max(1, canvas.height / 24 | 0); q.imageSmoothingQuality = 'high'; q.drawImage(canvas, 0, 0, c.width, c.height);
			g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.imageSmoothingQuality = 'high'; g.drawImage(c, 0, 0, canvas.width, canvas.height); g.restore(); i += 1; break; }
		case 6: plate(words[D[i + 1]], D[i + 2], D[i + 3], D[i + 4], D[i + 5], D[i + 6]); i += 7; break;
		default: throw Error('unknown brush ' + D[i] + ' at ' + i);
	}
}

// ---- fingers, mouse and keys. A tower can be dragged from the tray onto the island, or tapped and then placed.
let held = null, touch = false;
const onBoard = n => n === 'Island' || n === '';
canvas.addEventListener('pointerdown', e => {
	wake(); audio?.resume?.(); touch = e.pointerType !== 'mouse'; T.touch(touch ? 1 : 0); if (e.button === 2) { const [x, y] = spot(e.clientX, e.clientY); T.move(x, y); T.key('RightMouseButton'); return; }
	canvas.setPointerCapture(e.pointerId); const [x, y] = spot(e.clientX, e.clientY), name = T.under(x, y); held = { name, x, y, far: false }; T.move(x, y);
	if (name === 'Canvas') { T.key('LeftMouseButton'); held.pen = true; return; } // drawing an island
	if (/^(TideKit|Hero\d)/.test(name)) { T.click(x, y); held.tray = true; }
});
/** A finger hides what's under it, so the tower hangs a little above. */
const lift = () => touch && held && !held.pen && (held.tray || held.far) ? 90 : 0;
canvas.addEventListener('pointermove', e => {
	const [x, y] = spot(e.clientX, e.clientY); if (held && Math.hypot(x - held.x, y - held.y) > 40) held.far = true;
	if (!touch || held) T.move(x, y - lift());
});
canvas.addEventListener('pointerup', e => {
	if (!held) return; const [x, y] = spot(e.clientX, e.clientY), up = lift(), name = T.under(x, y), was = held; held = null;
	if (was.pen) { T.up(x, y); return; }
	if (was.tray) { if (was.far && onBoard(name)) T.click(x, y - up); }
	else if (was.name === name && (!was.far || onBoard(name))) T.click(x, y - (was.far ? up : 0));
	if (touch) T.move(-500, -500);
});
canvas.addEventListener('pointercancel', () => { held = null; }); canvas.addEventListener('contextmenu', e => e.preventDefault());
const KEYS = { Escape: 'Escape', Enter: 'Enter', ' ': 'SpaceBar', ArrowLeft: 'Left', ArrowRight: 'Right', ArrowUp: 'Up', ArrowDown: 'Down', Tab: 'Tab', Delete: 'Delete', Backspace: 'Delete', 1: 'One', 2: 'Two', 3: 'Three', 4: 'Four', 5: 'Five', 6: 'Six', 7: 'Seven', 8: 'Eight', 9: 'Nine', 0: 'Zero' };
addEventListener('keydown', e => {
	if (e.key === 'F1' || e.key === '`') { e.preventDefault(); show($('try').hidden); return; }
	if (e.ctrlKey || e.metaKey || e.altKey) return; wake(); const k = KEYS[e.key] || (/^[a-z]$/i.test(e.key) ? e.key.toUpperCase() : ''); if (!k) return; e.preventDefault(); T.key(k);
});

// ---- F1
const keep = () => { const o = {}; for (let i = 0; i < T.lines(); ++i) { const [, , , off, key, v] = T.line(i).split('\t'); if (key && off) o[key] = +v; } try { localStorage.setItem('tide-f1', JSON.stringify(o)); } catch {} };
function show(on) {
	const box = $('try'); box.hidden = !on; T.panel(on ? 1 : 0); if (!on) return; box.textContent = '';
	const h = document.createElement('h2'), x = document.createElement('button'); h.append('Things to try', x); x.textContent = 'Close'; x.onclick = () => show(false); box.append(h);
	for (let i = 0; i < T.lines(); ++i) {
		const [name, value, kind, off] = T.line(i).split('\t'), row = document.createElement('div'), b = (t, way) => { const e = document.createElement('button'); e.textContent = t; e.onclick = () => { T.change(i, way); keep(); const top = box.scrollTop; show(true); box.scrollTop = top; }; return e; }; row.className = 'line' + (off ? ' off' : '') + (kind === 'do' ? ' do' : '');
		if (kind === 'do') row.append(b(name, 0)); else { const s = document.createElement('span'), v = document.createElement('b'); s.textContent = name; v.textContent = value; row.append(s, ...(kind === 'switch' ? [v, b('switch', 1)] : [b('−', -1), v, b('+', 1)])); if (off) row.append(b('reset', 0)); }
		box.append(row);
	}
}
$('gear').onclick = () => show($('try').hidden);

T.open(); T.touch(matchMedia('(pointer: coarse)').matches ? 1 : 0); try { const o = JSON.parse(localStorage.getItem('tide-f1') || '{}'); for (let i = 0; i < T.lines(); ++i) { const k = T.line(i).split('\t')[4]; if (k in o) T.put(i, o[k]); } } catch {}
const step = dt => { const at = T.frame(dt, W, 1080, pN); draw(at, M.HEAP32[pN >> 2]); };
$('wait').hidden = true; $('gear').hidden = false;
window.tide = { T, step, band: () => BAND.map(g => +g.value.toFixed(2)), hear: () => audio, spotOf: n => { T.spot(n, pN); return [M.HEAPF32[pN >> 2], M.HEAPF32[(pN >> 2) + 1]]; }, state: () => JSON.parse(T.state()), side: () => (W - 1920) / 2, at: (x, y) => { T.place(x, y, pN); return [M.HEAPF32[pN >> 2], M.HEAPF32[(pN >> 2) + 1]]; }, ready: () => [...isles.values()].every(o => o.pic), glass: (x, y) => { y += (H - 1080) / 2; return turned ? [wide - y * K, x * K] : [x * K, y * K]; } };
if (!Q.has('hold')) { let last = performance.now(); const tick = t => { const dt = Math.min(.1, (t - last) / 1000); last = t; step(dt); requestAnimationFrame(tick); }; requestAnimationFrame(tick); }
