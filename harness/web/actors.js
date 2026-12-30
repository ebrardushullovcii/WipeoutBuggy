// Draws the crowd, the bosses and the weapons with the game's own models and movements. The game says which frame everybody is in; models.bin has all of them.
import * as THREE from 'three';

const W = 1536, SKIN = `
uniform highp sampler2D Moves; attribute vec4 pose, more; attribute vec3 bones, weights; varying vec4 vLook;
mat4 Move(float from, float bone) { int i = int(from) + int(bone) * 3; ivec2 p = ivec2(i % ${W}, i / ${W}); vec4 a = texelFetch(Moves, p, 0), b = texelFetch(Moves, p + ivec2(1, 0), 0), c = texelFetch(Moves, p + ivec2(2, 0), 0); return mat4(a.x, b.x, c.x, 0., a.y, b.y, c.y, 0., a.z, b.z, c.z, 0., a.w, b.w, c.w, 1.); }
mat4 All(float from) { mat4 m = Move(from, bones.x) * weights.x; if (weights.y > 0.) m += Move(from, bones.y) * weights.y; if (weights.z > 0.) m += Move(from, bones.z) * weights.z; return m; }
mat4 Between(float from, float part) { mat4 m = All(from); return part > .02 ? m * (1. - part) + All(from + more.x) * part : m; }
mat4 Pose() { mat4 m = Between(pose.y, more.z); return pose.z < .98 ? m * pose.z + Between(pose.x, more.y) * (1. - pose.z) : m; }
`;

export class Actors {
	constructor(scene, bin, head) {
		this.scene = scene; this.bin = bin; this.head = head; this.pools = new Map(); this.looks = new Map(); this.maps = new Map(); this.eye = new THREE.Vector3(); this.clips = new Map();
		this.blank = document.createElement('canvas'); this.blank.width = this.blank.height = 1; const x = this.blank.getContext('2d'); x.fillStyle = '#c9a27a'; x.fillRect(0, 0, 1, 1); // until its picture is there
		const [at, n] = head.moves, rows = Math.ceil(n / W), a = new Uint16Array(W * rows * 4); a.set(new Uint16Array(bin, at, n * 4));
		this.moves = new THREE.DataTexture(a, W, rows, THREE.RGBAFormat, THREE.HalfFloatType); this.moves.needsUpdate = true;
	}
	/** The crowd's own pictures, which are needed at once. */
	async ready() { for (const n of ['Kip_0', 'SmallA_0', 'SmallB_0', 'SmallC_0', 'Hunter_0', 'Gear1_0', 'Squirt_Gun']) if (this.has(n)) for (const g of this.head.models[n].lods[0][5]) this.picture(this.head.paints[g[0]].pic); await new Promise(r => setTimeout(r, 60)); }
	has(name) { return name in this.head.models; }
	picture(i) {
		if (!this.maps.has(i)) {
			const [at, n] = this.head.pictures[i], t = new THREE.Texture(this.blank); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; t.userData.late = true; this.maps.set(i, t);
			createImageBitmap(new Blob([new Uint8Array(this.bin, at, n)], { type: 'image/webp' })).then(b => { t.dispose(); t.image = b; t.needsUpdate = true; t.userData.late = false; }); t.needsUpdate = true;
		}
		return this.maps.get(i);
	}
	patch() {
		return s => {
			s.uniforms.Moves = { value: this.moves };
			s.vertexShader = SKIN + s.vertexShader.replace('void main() {', 'void main() {\nmat4 mine = Pose();').replace('#include <beginnormal_vertex>', 'vec3 objectNormal = mat3(mine) * normal;').replace('#include <begin_vertex>', 'vec3 transformed = (mine * vec4(position, 1.)).xyz; vLook = vec4(pose.w, more.w, 0., 0.);');
			// Flash and ice, and a fine grid of holes for whoever is on the way out.
			s.fragmentShader = 'varying vec4 vLook;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\nfloat there = fract(vLook.y) * 1.01; if (there < .97 && there < fract(52.98 * fract(dot(gl_FragCoord.xy, vec2(.0671, .00584))))) discard;')
				.replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb = mix(mix(diffuseColor.rgb, vec3(.45, .8, 1.), step(1., vLook.y) * .65), vec3(1.), clamp(vLook.x, 0., 1.) * .8);');
		};
	}
	material(i) {
		if (!this.looks.has(i)) {
			const p = this.head.paints[i], c = p.color || [1, 1, 1, 1], o = { map: p.pic === undefined ? null : this.picture(p.pic), color: new THREE.Color(c[0], c[1], c[2]), side: p.lit ? THREE.FrontSide : THREE.DoubleSide };
			if (p.see) Object.assign(o, { transparent: true, opacity: Math.max(c[3], .12), depthWrite: false });
			const m = p.glow ? new THREE.MeshBasicMaterial(o) : new THREE.MeshLambertMaterial(o); m.onBeforeCompile = this.patch(); this.looks.set(i, m);
		}
		return this.looks.get(i);
	}
	shape([at, n, corners, size, far, groups], room) {
		const g = new THREE.BufferGeometry(), b = this.bin, up = x => x + 3 & ~3; let k = at;
		const take = (T, w, f) => { const a = new T(b, k, n * w); k += up(a.byteLength); return f ? Float32Array.from(a, v => v * f) : a; };
		g.setAttribute('position', new THREE.BufferAttribute(take(Int16Array, 3, size / 32767), 3)); g.setAttribute('uv', new THREE.BufferAttribute(take(Int16Array, 2, far / 32767), 2)); g.setAttribute('normal', new THREE.BufferAttribute(take(Int8Array, 3, 1 / 127), 3));
		g.setAttribute('bones', new THREE.BufferAttribute(Float32Array.from(take(Uint8Array, 3)), 3)); g.setAttribute('weights', new THREE.BufferAttribute(take(Uint8Array, 3, 1 / 255), 3));
		g.setIndex(new THREE.BufferAttribute(new (n < 65536 ? Uint16Array : Uint32Array)(b, k, corners), 1)); for (const [m, from, count] of groups) g.addGroup(from, count, m);
		return this.room(g, room);
	}
	room(g, n) { for (const a of ['pose', 'more']) { const x = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); x.setUsage(THREE.DynamicDrawUsage); g.setAttribute(a, x); } return g; }
	pool(name, lod) {
		const key = name + '|' + lod; let p = this.pools.get(key); if (p) return p;
		const M = this.head.models[name], L = M.lods[lod], g = this.shape(L, 16), paints = L[5].map(x => x[0]); g.groups.forEach((x, i) => x.materialIndex = i);
		p = { g, mats: paints.map(i => this.material(i)), used: 0, seen: 0, shade: paints.some(i => !this.head.paints[i].see && !this.head.paints[i].glow) && lod < 2, step: M.bones * 3, clips: this.frames(M) }; this.pools.set(key, p); this.make(p, 16); return p;
	}
	make(p, n) {
		const old = p.mesh; if (old) { this.scene.remove(old); const [a, b] = [p.g.attributes.pose.array, p.g.attributes.more.array]; p.g.dispose(); this.room(p.g, n); p.g.attributes.pose.array.set(a); p.g.attributes.more.array.set(b); }
		const m = p.mesh = new THREE.InstancedMesh(p.g, p.mats.length > 1 ? p.mats : p.mats[0], n); m.frustumCulled = false; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); m.castShadow = p.shade; m.count = 0; if (old) { m.instanceMatrix.array.set(old.instanceMatrix.array); old.dispose(); }
		m.customDepthMaterial = this.depth ??= (() => { const d = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); d.onBeforeCompile = this.patch(); return d; })(); p.room = n; this.scene.add(m);
	}
	// Which clip a frame of the game belongs to, and where that is here.
	frames(M) {
		const key = JSON.stringify(M.clips); if (!this.clips.has(key)) { const most = Math.max(...M.clips.map(c => c[0] + c[1])), at = new Int16Array(most + 1).fill(-1); M.clips.forEach((c, i) => at.fill(i, c[0], c[0] + c[1])); this.clips.set(key, { at, list: M.clips }); }
		return this.clips.get(key);
	}
	begin(eye) { this.eye.copy(eye); for (const p of this.pools.values()) p.used = 0; }
	/** One of them. o: its place here. G from a on: last frame, frame, how far between, flash, ice, wet, how much of it is there. */
	add(name, o, G, a) {
		const M = this.head.models[name]; let lod = 0; if (M.lods.length > 1) { const far = o.position.distanceTo(this.eye) / Math.max(o.scale.x, .6) * this.rough; lod = M.lods.length === 2 ? +(far > 45) : far < 14 ? 0 : far < 48 ? 1 : 2; }
		const p = this.pool(name, lod), i = p.used++; if (i >= p.room) this.make(p, p.room * 2);
		this.find(p, G[a]); const a0 = this.first, a1 = this.part; this.find(p, G[a + 1]); o.updateMatrix(); p.mesh.setMatrixAt(i, o.matrix); const P = p.g.attributes.pose.array, Q = p.g.attributes.more.array; i4 = i * 4;
		P[i4] = a0; P[i4 + 1] = this.first; P[i4 + 2] = G[a + 2]; P[i4 + 3] = G[a + 3]; Q[i4] = p.step; Q[i4 + 1] = a1; Q[i4 + 2] = this.part; Q[i4 + 3] = Math.min(.99, Math.max(0, G[a + 6])) + (G[a + 4] > .5 ? 1 : 0);
	}
	find(p, f) {
		const { at, list } = p.clips, c = list[at[Math.max(0, Math.min(at.length - 1, Math.floor(f)))]] || list[0], [from, count, first, n] = c, t = Math.max(0, Math.min(n - 1, (f - from) * (n - 1) / Math.max(1, count - 1))), i = Math.floor(t);
		this.first = first + i * p.step; this.part = i + 1 < n ? t - i : 0;
	}
	end() {
		for (const p of this.pools.values()) { const m = p.mesh, n = p.used; m.count = n; m.visible = n > 0 && !p.mats.some(x => x.map?.userData.late); if (!n) continue; for (const x of [m.instanceMatrix, p.g.attributes.pose, p.g.attributes.more]) { x.clearUpdateRanges(); x.addUpdateRange(0, n * x.itemSize); x.needsUpdate = true; } }
	}
}
Actors.prototype.rough = 1; let i4 = 0;
