// The land of Road Trip and everything that stands on it, for page.js. What stands where comes from the game, only the drawing is made here.
import * as THREE from 'three';

/** bin and index are scenery.bin and scenery.json of art/scenery.py, game is the module, trip has its functions: land, sights and fell. */
export function makeLand(scene, bin, index, game, trip) {
	const tiles = new Map(), sights = new Map(), group = new THREE.Group(), O = new THREE.Object3D(), Q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0); scene.add(group);
	const linear = v => v < .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4, corners = []; for (let y = 0; y < 32; ++y) for (let x = 0; x < 32; ++x) { const a = y * 33 + x; corners.push(a, a + 33, a + 1, a + 1, a + 33, a + 34); }
	const ground = new THREE.MeshLambertMaterial({ vertexColors: true }), solid = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), far = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
	// A sight shows through the haze, or nobody could head for it.
	far.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <fog_fragment>', '#ifdef USE_FOG\n gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, .72 * smoothstep(fogNear * 1.5, fogFar * 2.4, vFogDepth));\n#endif'); };
	const shape = i => {
		const [, , at, n, size] = index[i]; if (!n) return null; const p = new Int16Array(bin, at, n * 3), c = new Uint8Array(bin, at + n * 6, n * 3), pos = new Float32Array(n * 3), col = new Float32Array(n * 3), g = new THREE.BufferGeometry();
		for (let k = 0; k < n * 3; ++k) { pos[k] = p[k] * size / 32767; col[k] = linear(c[k] / 255); }
		g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
	};
	const REACH = { Field: 2, Small: 3, Big: 4 }, models = index.map(([, kind], i) => ({ kind, reach: REACH[kind] ?? 0, shape: null, mesh: null, i }));
	const count = game._malloc(4), list = (f, ...a) => { const p = f(...a, count) >> 2; return game.HEAPF32.slice(p, p + game.getValue(count, 'i32')); };
	let stale = true, centre = [1e9, 1e9];

	function stand(t, k, turn) {
		O.position.set(t.oy + t.a[k + 2] / 100, t.a[k + 3] / 100, -(t.ox + t.a[k + 1] / 100)); O.quaternion.setFromAxisAngle(UP, -t.a[k + 4] * Math.PI / 180); if (turn) O.quaternion.premultiply(turn); O.scale.setScalar(t.a[k + 5]); O.updateMatrix(); return O.matrix;
	}
	function tile(x, y) {
		const a = list(trip.land, x, y), pos = new Float32Array(33 * 33 * 3), col = new Float32Array(33 * 33 * 3), g = new THREE.BufferGeometry();
		for (let j = 0; j < 33; ++j) for (let i = 0; i < 33; ++i) { const k = j * 33 + i; pos.set([j * 3, a[k * 4] / 100, -i * 3], k * 3); col.set([linear(a[k * 4 + 1]), linear(a[k * 4 + 2]), linear(a[k * 4 + 3])], k * 3); }
		g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setIndex(corners); g.computeVertexNormals();
		const m = new THREE.Mesh(g, ground); m.receiveShadow = true; m.position.set(y * 96, 0, -x * 96); group.add(m);
		// Six numbers for each thing: model, place on the tile, turn and size. Its place in this list is its number for the ones that fall.
		return { x, y, ox: x * 96, oy: y * 96, m, a: a.slice(4356), at: [], down: new Map() };
	}
	function plant() {
		stale = false; const use = models.map(() => []);
		for (const t of tiles.values()) { const d = Math.max(Math.abs(t.x - centre[0]), Math.abs(t.y - centre[1])); for (let k = 0; k < t.a.length; k += 6) if (d <= models[t.a[k]].reach) use[t.a[k]].push(t, k); t.at.length = 0; }
		for (const m of models) {
			const u = use[m.i], n = u.length / 2; if (!n) { if (m.mesh) m.mesh.count = 0; continue; }
			m.shape ??= shape(m.i); if (!m.shape) continue;
			if (!m.mesh || m.mesh.instanceMatrix.count < n) { if (m.mesh) { group.remove(m.mesh); m.mesh.dispose(); } m.mesh = new THREE.InstancedMesh(m.shape, solid, Math.ceil(n * 1.4) + 8); m.mesh.frustumCulled = false; m.mesh.castShadow = m.kind !== 'Field'; m.mesh.receiveShadow = m.kind === 'Big'; group.add(m.mesh); }
			for (let i = 0; i < n; ++i) { const t = u[i * 2], k = u[i * 2 + 1]; t.at[k / 6] = i; m.mesh.setMatrixAt(i, stand(t, k, t.down.get(k / 6))); }
			m.mesh.count = n; m.mesh.instanceMatrix.needsUpdate = true;
		}
	}
	/** Makes the land around a place, given in the game's cm: one tile for each picture, or all at once. */
	function follow(cx, cy, all) {
		const X = Math.floor(cx / 9600), Y = Math.floor(cy / 9600); if (X !== centre[0] || Y !== centre[1]) { centre = [X, Y]; stale = true; }
		for (const [k, t] of tiles) if (Math.max(Math.abs(t.x - X), Math.abs(t.y - Y)) > 5) { group.remove(t.m); t.m.geometry.dispose(); tiles.delete(k); }
		let made = 0;
		for (let r = 0; r <= 4 && (all || !made); ++r) for (let y = -r; y <= r && (all || !made); ++y) for (let x = -r; x <= r && (all || !made); ++x) { if (Math.max(Math.abs(x), Math.abs(y)) !== r) continue; const k = `${X + x},${Y + y}`; if (!tiles.has(k)) { tiles.set(k, tile(X + x, Y + y)); ++made; stale = true; } }
		if (stale) plant();
		const S = list(trip.sights), seen = new Set();
		for (let i = 0; i < S.length; i += 9) {
			const k = `${S[i]},${S[i + 1]}`; seen.add(k); let s = sights.get(k);
			if (!s) { const g = models[S[i + 2]].shape ??= shape(S[i + 2]); if (!g) continue; s = new THREE.Mesh(g, far); s.castShadow = true; s.position.set(S[i + 4] / 100, S[i + 5] / 100, -S[i + 3] / 100); s.quaternion.setFromAxisAngle(UP, -S[i + 6] * Math.PI / 180); s.scale.setScalar(S[i + 7]); group.add(s); sights.set(k, s); }
			s.userData.done = !!S[i + 8];
		}
		for (const [k, s] of sights) if (!seen.has(k)) { group.remove(s); sights.delete(k); }
		// Whatever falls over right now.
		const F = list(trip.fell);
		for (let i = 0; i < F.length; i += 7) { const t = tiles.get(`${F[i]},${F[i + 1]}`), s = F[i + 2], k = s * 6; if (!t || t.a[k] === undefined) continue; const q = new THREE.Quaternion(-F[i + 4], -F[i + 5], F[i + 3], F[i + 6]); t.down.set(s, q); const m = models[t.a[k]]; if (t.at[s] !== undefined && m.mesh) { m.mesh.setMatrixAt(t.at[s], stand(t, k, q)); m.mesh.instanceMatrix.needsUpdate = true; } }
	}
	function clear() { for (const t of tiles.values()) { group.remove(t.m); t.m.geometry.dispose(); } tiles.clear(); for (const s of sights.values()) group.remove(s); sights.clear(); stale = true; centre = [1e9, 1e9]; }
	return { follow, clear, tiles, sights };
}
