// Plays what the game says it would play: the same files at the same loudness and pitch, the loops, the music's layers, and the engine that the game makes sample by sample.
export class Sound {
	constructor(trip, game, get) { Object.assign(this, { trip, game, get, ctx: null, made: new Map(), loops: new Map(), voices: 0, last: new Map(), level: 1, humAt: 0 }); }
	async start() {
		if (this.ctx) { this.ctx.resume(); return; }
		const C = this.ctx = new (window.AudioContext || window.webkitAudioContext)(), press = C.createDynamicsCompressor(); this.out = C.createGain(); this.out.gain.value = this.level; press.threshold.value = -14; press.ratio.value = 5; this.out.connect(press).connect(C.destination);
		const ear = C.createAnalyser(); press.connect(ear); this.peak = () => { const a = new Float32Array(2048); ear.getFloatTimeDomainData(a); return Math.max(...a); }; // for tests
		const [bin, list] = await Promise.all([this.get('sounds.bin'), this.get('sounds.json', 'json')]); this.bin = bin; this.list = list;
	}
	loud(v) { this.level = v; if (this.ctx) this.out.gain.setTargetAtTime(v, this.ctx.currentTime, .05); }
	/** The file's name here: two songs stand in for all others, and only the first versions of a sound are in the page. */
	name(n) {
		if (this.list[n]) return n; const song = /^music_.*?(_last|_b)?_(\d_[a-z]+)$/.exec(n); if (song) return this.list[n = `music_trip${song[1] ? '_b' : ''}_${song[2]}`] ? n : null; const m = /^(.*)_(\d\d)$/.exec(n); if (m) for (let v = ((+m[2] - 1) % 3) + 1; v > 0; --v) { const k = `${m[1]}_${String(v).padStart(2, '0')}`; if (this.list[k]) return k; } return null;
	}
	load(n) { if (!this.made.has(n)) { const [at, size] = this.list[n]; this.made.set(n, this.ctx.decodeAudioData(this.bin.slice(at, at + size)).catch(() => null)); } return this.made.get(n); }
	/** eye: where the camera is and what is right of it, in the game's own centimetres. */
	frame(text, eye, right, still) {
		const C = this.ctx; if (!C || C.state !== 'running') return; if (!still) this.hum(); else this.humAt = 0; if (!this.list) return; const now = C.currentTime, on = new Set();
		for (const line of text.split('\n')) {
			if (!line) continue; const w = line.split(' ');
			if (w[0] === '*') { const n = this.name(w[1]); if (n) { on.add(n); this.loop(n, +w[2]); } continue; }
			const n = this.name(w[0]); if (!n || this.voices > 26 || now - (this.last.get(n) || -1) < .05) continue; let v = +w[1], pan = 0;
			if (+w[3]) { const d = [w[4] - eye[0], w[5] - eye[1], w[6] - eye[2]], far = Math.hypot(...d); v *= 10 ** (-3 * Math.max(0, Math.min(1, (far - 1500) / 10500))); pan = far > 300 ? .7 * (d[0] * right[0] + d[1] * right[1] + d[2] * right[2]) / far : 0; }
			if (v < .012) continue; this.last.set(n, now); ++this.voices;
			this.load(n).then(b => { if (!b) { --this.voices; return; } const s = C.createBufferSource(), g = C.createGain(), p = C.createStereoPanner(); s.buffer = b; s.playbackRate.value = +w[2] || 1; g.gain.value = Math.min(v, 1.5); p.pan.value = pan; s.connect(g).connect(p).connect(this.out); s.onended = () => { --this.voices; p.disconnect(); }; s.start(); });
		}
		for (const [n, l] of this.loops) if (!on.has(n) && l.g) { l.g.gain.setTargetAtTime(0, now, .1); if (now - l.at > 3) { l.s.stop(); l.g.disconnect(); this.loops.delete(n); } }
	}
	loop(n, v) {
		const C = this.ctx; let l = this.loops.get(n);
		if (!l) {
			this.loops.set(n, l = {}); this.load(n).then(b => { if (!b) return; const long = this.list[n][2] || b.duration, s = C.createBufferSource(), g = C.createGain(); s.buffer = b; s.loop = true; if (this.list[n][2]) { s.loopStart = .1; s.loopEnd = Math.min(b.duration, .1 + long); } g.gain.value = 0; s.connect(g).connect(this.out);
				const t = C.currentTime + .03; s.start(t, (this.list[n][2] ? .1 : 0) + (/^music_/.test(n) ? t % long : 0)); l.s = s; l.g = g; l.at = t; }); // the layers of a song run together
		}
		if (l.g) { l.at = C.currentTime; l.g.gain.setTargetAtTime(v, C.currentTime, .06); }
	}
	hum() {
		const C = this.ctx, N = 1024, R = 24000; if (this.humAt < C.currentTime) this.humAt = C.currentTime + .04;
		for (let i = 0; i < 6 && this.humAt < C.currentTime + .13; ++i) { const b = C.createBuffer(1, N, R), p = this.trip.hum(N, R) >> 2; b.copyToChannel(this.game.HEAPF32.slice(p, p + N), 0); const s = C.createBufferSource(); s.buffer = b; s.connect(this.out); s.start(this.humAt); this.humAt += N / R; }
	}
}
