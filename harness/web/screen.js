// The game's own screens: it paints them exactly as on the PC (engine/SlateTape.cpp writes down what it paints), and this draws them again.
const FONTS = ['BowlbyOne-Regular', 'BarlowSemiCondensed-Bold', 'BarlowSemiCondensed-ExtraBold', 'BarlowSemiCondensed-Black'], FACE = ['Sign', 'Bold', 'ExtraBold', 'Black'];
export class Screen {
	constructor(trip, game, get, canvas) { Object.assign(this, { trip, game, get, canvas, x: canvas.getContext('2d'), made: new Map(), dyed: new Map(), k: 1, blur: 0 }); }
	async start() {
		const [bin, list, photos] = await Promise.all([this.get('screens.bin'), this.get('screens.json', 'json'), this.get('photos.json', 'json')]); this.list = list; this.bin = bin; this.photos = photos;
		for (const L of [list, photos]) for (const n in L) if (L[n][0]) this.trip.picture(n, L[n][0], L[n][1]);
		const x = document.createElement('canvas').getContext('2d'), p = this.game._malloc(1024);
		await Promise.all(FONTS.map(async (f, i) => { const [, , at, size] = list['font ' + f], F = new FontFace(FACE[i], bin.slice(at, at + size)); await F.load(); document.fonts.add(F); }));
		FACE.forEach((f, i) => { x.font = `1000px ${f}`; const up = x.measureText('H'), w = new Float32Array(256); for (let c = 32; c < 256; ++c) w[c] = x.measureText(String.fromCharCode(c)).width / 1000; this.game.HEAPF32.set(w, p >> 2); this.trip.font(i, up.fontBoundingBoxAscent / 1000, up.fontBoundingBoxDescent / 1000, p); });
		// A few at a time and before they are needed, so that no card comes without its picture.
		(async () => { for (const n in list) if (list[n][0]) { this.picture(n); await new Promise(go => setTimeout(go, 4)); } })();
		return this;
	}
	picture(n) {
		if (this.made.has(n)) return this.made.get(n); this.made.set(n, null); const L = this.list[n] || this.photos[n]; if (!L) return null;
		(async () => { const bin = this.list[n] ? this.bin : await (this.album ||= this.get('photos.bin')); this.made.set(n, await createImageBitmap(new Blob([bin.slice(L[2], L[2] + L[3])], { type: 'image/webp' }))); })(); return null;
	}
	dye(n, c) {
		const i = this.picture(n), p = c.slice(5, -1).split(',').map(Number); if (!i || p[0] > 250 && p[1] > 250 && p[2] > 250) return [i, p[3]]; const id = n + p.slice(0, 3); let d = this.dyed.get(id);
		if (!d) { d = Object.assign(document.createElement('canvas'), { width: i.width, height: i.height }); const y = d.getContext('2d'); y.drawImage(i, 0, 0); y.globalCompositeOperation = 'multiply'; y.fillStyle = `rgb(${p.slice(0, 3)})`; y.fillRect(0, 0, d.width, d.height); y.globalCompositeOperation = 'destination-in'; y.drawImage(i, 0, 0); if (this.dyed.size > 300) this.dyed.clear(); this.dyed.set(id, d); }
		return [d, p[3]];
	}
	way(m) { const k = this.k; this.x.setTransform(m[0] * k, m[1] * k, m[2] * k, m[3] * k, m[4] * k, m[5] * k); }
	F(m, w, h, r, c) { const x = this.x; this.way(m); x.fillStyle = c; x.beginPath(); x.roundRect(0, 0, w, h, Math.max(0, Math.min(r, w / 2, h / 2))); x.fill(); }
	P(n, m, w, h, u, v, U, V, tile, c) {
		const [i, a] = this.dye(n, c); if (!i || a <= 0) return; const x = this.x, X = i.width, Y = i.height; this.way(m); x.globalAlpha = a; const put = (at, wide) => x.drawImage(i, u * X, v * Y, Math.max(.01, (U - u) * X * wide / (tile || w)), Math.max(.01, (V - v) * Y), at, 0, wide + (U < 1 ? .7 : 0), h + (V < 1 ? .7 : 0));
		if (tile) for (let at = 0; at < w; at += tile) put(at, Math.min(tile, w - at)); else put(0, w); x.globalAlpha = 1;
	}
	T(s, m, f, px, up, gap, o, c, oc) { const x = this.x; this.way(m); x.font = `${px}px ${FACE[f]}`; x.letterSpacing = gap + 'px'; if (o) { x.lineJoin = 'round'; x.lineWidth = o * 2; x.strokeStyle = oc; x.strokeText(s, 0, up); } x.fillStyle = c; x.fillText(s, 0, up); }
	L(p, w, c) { const x = this.x; this.way([1, 0, 0, 1, 0, 0]); x.strokeStyle = c; x.lineWidth = w; x.lineJoin = 'round'; x.lineCap = 'butt'; x.beginPath(); for (let i = 0; i < p.length; i += 2) x[i ? 'lineTo' : 'moveTo'](p[i], p[i + 1]); if (p.length > 4 && Math.hypot(p[0] - p.at(-2), p[1] - p.at(-1)) < .5) x.closePath(); x.stroke(); }
	tri(p) { const x = this.x; x.beginPath(); for (let i = 0; i < p.length; i += 6) { let q = p.slice(i, i + 6); if ((q[2] - q[0]) * (q[5] - q[1]) - (q[4] - q[0]) * (q[3] - q[1]) < 0) q = [q[0], q[1], q[4], q[5], q[2], q[3]]; x.moveTo(q[0], q[1]); x.lineTo(q[2], q[3]); x.lineTo(q[4], q[5]); x.closePath(); } x.fill(); }
	S(p, c) { this.way([1, 0, 0, 1, 0, 0]); this.x.fillStyle = c; this.tri(p); }
	G(p, a, b, d, e, c, l) { this.way([1, 0, 0, 1, 0, 0]); const g = this.x.createLinearGradient(a, b, d, e); g.addColorStop(0, c); g.addColorStop(1, l); this.x.fillStyle = g; this.tri(p); }
	B(s) { this.soft = Math.max(this.soft, s); } // the world behind goes soft, not what is drawn on it already
	/** Draws everything again. Gives back how soft the world behind should be, in CSS pixels. */
	draw(dt) {
		const W = innerWidth, H = innerHeight, d = Math.min(devicePixelRatio, 2), scale = Math.max(.4, Math.min(W / 1920, H / 1080)), w = Math.round(W * d), h = Math.round(H * d), c = this.canvas; if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
		const text = this.trip.screen(W, H, dt), x = this.x; this.k = scale * d; this.scale = scale; this.soft = 0; x.resetTransform(); x.clearRect(0, 0, w, h); x.textBaseline = 'alphabetic'; x.textAlign = 'left';
		for (const line of text.split('\n')) if (line.length > 2) this[line[0]](...JSON.parse('[' + line.slice(2, line.lastIndexOf(')')) + ']'));
		return this.soft * scale;
	}
}
