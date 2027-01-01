// The land of Road Trip and everything that stands on it, for page.js. What stands where comes from the game, only the drawing is made here.
import * as THREE from 'three';

/** bin and index are scenery.bin and scenery.json of art/scenery.py, game is the module, trip has its functions: land, sights and fell. */
export function makeLand(scene, bin, index, game, trip) {
	const tiles = new Map(), sights = new Map(), group = new THREE.Group(), O = new THREE.Object3D(), Q = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0); scene.add(group);
	const linear = v => v < .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4, corners = []; for (let y = 0; y < 32; ++y) for (let x = 0; x < 32; ++x) { const a = y * 33 + x; corners.push(a, a + 33, a + 1, a + 1, a + 33, a + 34); }
	const clock = { value: 0 }, eye = { value: new THREE.Vector3() }, light = matchMedia('(pointer: coarse)').matches || new URLSearchParams(location.search).has('touch');
	const ground = new THREE.MeshLambertMaterial({ vertexColors: true }), solid = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), far = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }), skin = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
	skin.polygonOffset = true; skin.polygonOffsetFactor = skin.polygonOffsetUnits = -3;
	// Every corner of the water knows how deep it is there. That makes the foam at the shore, the clear shallows and the dark deep.
	const water = new THREE.MeshLambertMaterial({ vertexColors: true, transparent: true });
	water.onBeforeCompile = s => {
		s.uniforms.uClock = clock; s.vertexShader = 'attribute float deep; varying float vDeep; varying vec3 vPlace;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvPlace = position; vDeep = deep;');
		s.fragmentShader = 'uniform float uClock; varying vec3 vPlace; varying float vDeep;\n' + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
	{
		vec2 p = vPlace.xz * .34; float t = uClock;
		vec2 q = p + .55 * vec2(sin(p.y * 1.7 + t * .9), cos(p.x * 1.5 - t * .8)); q += .35 * vec2(sin(q.y * 3.1 - t * 1.3), cos(q.x * 2.7 + t * 1.1));
		float net = 1. - abs(sin(q.x) * .5 + sin(q.y + q.x * .4) * .5), close = 1. - smoothstep(30., 130., length(vViewPosition)), wave = sin(p.x * 1.9 + p.y * .7 + t * .7) + sin(p.y * 2.3 - p.x * .6 - t * .5);
		diffuseColor.rgb += (.04 + .26 * close) * smoothstep(.90, 1., net) * vec3(.75, 1., 1.);
		float foam = 1. - smoothstep(.05, .13, vDeep - .045 * wave), line = smoothstep(.05, .0, abs(vDeep - .27 - .07 * sin(t * .8 + p.x * .5) - .05 * wave));
		diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.95, .99, .98), clamp(foam + .55 * line, 0., 1.));
		diffuseColor.a = mix(.72, .96, smoothstep(.1, .5, vDeep) ) ; diffuseColor.a = max(diffuseColor.a, foam) * smoothstep(-.02, .02, vDeep);
	}`).replace('#include <fog_fragment>', '#ifdef USE_FOG\n gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, .45 * smoothstep(20., 170., vFogDepth));\n#endif\n#include <fog_fragment>');
	};
	// Where something is about to hit: painted on the ground itself, so it follows every dune. A circle fills up until it hits, a lane has arrows, and a front is a ring that runs outward.
	const MOST = light ? 14 : 30, marks = { uMany: { value: 0 }, uMarkA: { value: Array.from({ length: MOST }, () => new THREE.Vector4()) }, uMarkB: { value: Array.from({ length: MOST }, () => new THREE.Vector4()) }, uMarkC: { value: Array.from({ length: MOST }, () => new THREE.Vector4()) } };
	const warn = s => {
		Object.assign(s.uniforms, marks); s.uniforms.uClock = clock; s.vertexShader = 'varying vec3 vSpot;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvSpot = (modelMatrix * vec4(position, 1.)).xyz;');
		s.fragmentShader = (s.fragmentShader.includes('uniform float uClock') ? '' : 'uniform float uClock;\n') + `varying vec3 vSpot; uniform int uMany; uniform vec4 uMarkA[${MOST}], uMarkB[${MOST}], uMarkC[${MOST}];\n` + s.fragmentShader.replace('#include <opaque_fragment>', `
	for (int i = 0; i < uMany; ++i) {
		vec4 A = uMarkA[i], B = uMarkB[i], C = uMarkC[i]; vec2 d = vSpot.xz - A.xy; float kind = A.w, wide = B.z, share = C.x, fade = C.z, on = 0., far; vec3 tint = mix(vec3(1., .30, .02), vec3(.95, .03, .03), share);
		if (kind < .5) { far = length(d); if (far > wide) continue; on = max(.42, .85 * step(far, wide * share)); if (far > wide - .55) { on = 1.; tint = mix(tint, vec3(1., .95, .8), step(wide - .22, far)); } }
		else if (kind < 1.5) {
			float along = dot(d, B.xy), across = abs(d.x * B.y - d.y * B.x); if (along < 0. || along > B.w || across > wide) continue;
			float arrow = step(.55, fract((along + across * .8) / 5. - uClock * 1.6)); on = max(.38 + .4 * arrow, .6 * step(along, B.w * share)); if (across > wide - .5) { on = 1.; tint = mix(tint, vec3(1., .95, .8), step(wide - .2, across)); } on *= smoothstep(0., 3., along) * smoothstep(0., 3., B.w - along);
		} else if (kind > 2.5 && kind < 3.5) { far = length(d); if (far > wide || far < B.w) continue; on = max(.42, .85 * step(far - B.w, (wide - B.w) * share)); if (min(wide - far, far - B.w) < .55) { on = 1.; tint = mix(tint, vec3(1., .95, .8), step(min(wide - far, far - B.w), .22)); }
		} else if (kind > 3.5) { far = length(d); float along = dot(d, B.xy), across = abs(d.x * B.y - d.y * B.x), turn = atan(across, along), rim = min(wide - far, far * (B.w * 100. - turn)); if (rim < 0.) continue; on = max(.42, .85 * step(far, wide * share)); if (rim < .55) { on = 1.; tint = mix(tint, vec3(1., .95, .8), step(rim, .22)); }
		} else { far = length(d); float r = C.y; if (share < 1.) { if (far > 6.) continue; on = max(.35, step(5.5, far)); } else { if (abs(far - r) > 1.6) continue; on = 1. - abs(far - r) / 1.7; tint = mix(vec3(1., .13, .06), vec3(1., .95, .7), on * on); on = min(1., on * 1.6); } }
		if (share >= 1. && (kind < 1.5 || kind > 2.5)) tint = vec3(1., .9, .6);
		outgoingLight = mix(outgoingLight, tint, on * fade * .9);
	}
#include <opaque_fragment>`);
	};
	skin.onBeforeCompile = warn;
	// The dirt roads of trip_ground.hlsl, made simple: a crumbly edge, two ruts and a strip between them.
	ground.onBeforeCompile = s => {
		warn(s); s.vertexShader = 'attribute vec2 road; varying vec2 vRoad;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvRoad = road;');
		s.fragmentShader = 'varying vec2 vRoad;\n' + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
	if (vRoad.y > .01) {
		vec2 p = vSpot.xz; float crumb = sin(p.x * 1.3 + sin(p.y * .9) * 1.7) * sin(p.y * 1.1 + sin(p.x * .7) * 1.9), off = abs(vRoad.x) + crumb * .45, px = fwidth(vRoad.x);
		float on = (1. - smoothstep(4.1, 4.7 + px, off)) * vRoad.y, rut = (1. - smoothstep(.35, .8 + px, abs(abs(vRoad.x) - 1.55 + crumb * .12))) * on;
		diffuseColor.rgb *= mix(vec3(1.), vec3(.66, .46, .33) * (1. + .07 * crumb), on); diffuseColor.rgb *= 1. - .3 * rut; diffuseColor.rgb *= 1. - .22 * (1. - smoothstep(.1, .8 + px, abs(off - 4.8))) * vRoad.y;
	}`);
	}; { const wet = water.onBeforeCompile; water.onBeforeCompile = s => { wet(s); warn(s); }; }
	ground.customProgramCacheKey = () => 'ground'; skin.customProgramCacheKey = () => 'skin'; water.customProgramCacheKey = () => 'water';
	/** D has eleven numbers for each: kind, place, way, radius, length, share, front, how solid, whether it hurts. x and y are where the car is. */
	function mark(D, n, x, y) {
		const all = []; for (let i = 0; i < n; ++i) { const a = i * 11; all.push([Math.hypot(D[a + 1] - x, D[a + 2] - y) - D[a + 5], a]); } if (n > MOST) all.sort((p, q) => p[0] - q[0]); const m = marks.uMany.value = Math.min(n, MOST);
		for (let i = 0; i < m; ++i) { const a = all[i][1]; marks.uMarkA.value[i].set(D[a + 2] / 100, -D[a + 1] / 100, D[a + 10], D[a]); marks.uMarkB.value[i].set(D[a + 4], -D[a + 3], D[a + 5] / 100, D[a + 6] / 100); marks.uMarkC.value[i].set(D[a + 7], D[a + 8] / 100, D[a + 9], 0); }
	}
	// Whatever stands between the camera and the car gets holes, so a hangar never hides the car. Its shadow stays.
	const cut = s => { s.uniforms.uEye = eye; s.fragmentShader = 'uniform vec3 uEye;\n' + s.fragmentShader.replace('#include <clipping_planes_fragment>', `#include <clipping_planes_fragment>
	{
		vec3 car = (viewMatrix * vec4(uEye, 1.)).xyz, at = -vViewPosition; float t = dot(at, car) / dot(car, car), off = length(at - car * clamp(t, 0., 1.)), hole = (1. - smoothstep(2.2, 4.6, off)) * (1. - smoothstep(.86, .98, t));
		vec2 c = mod(floor(gl_FragCoord.xy), 4.); float grid = mod(c.x * 2. + c.y * 3. + floor(c.y / 2.) * 5. + floor(c.x / 2.) * 9., 16.) / 16.;
		if (hole * .97 > grid + .03 || length(at) < 1.6) discard;
	}`); };
	solid.onBeforeCompile = cut;
	// A sight shows through the haze, or nobody could head for it.
	far.onBeforeCompile = s => { cut(s); s.fragmentShader = s.fragmentShader.replace('#include <fog_fragment>', '#ifdef USE_FOG\n gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, .72 * smoothstep(fogNear * 1.5, fogFar * 2.4, vFogDepth));\n#endif'); };
	const shape = i => {
		const [, , at, n, size] = index[i]; if (!n) return null; const p = new Int16Array(bin, at, n * 3), c = new Uint8Array(bin, at + n * 6, n * 3), pos = new Float32Array(n * 3), col = new Float32Array(n * 3), g = new THREE.BufferGeometry();
		for (let k = 0; k < n * 3; ++k) { pos[k] = p[k] * size / 32767; col[k] = linear(c[k] / 255); }
		g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
	};
	const RADIUS = light ? 3 : 4, REACH = light ? { Field: 1, Tuft: 1, Small: 2, Big: 3 } : { Field: 2, Tuft: 2, Small: 3, Big: 4 }, models = index.map(([, kind], i) => ({ kind, reach: REACH[kind] ?? 0, shape: null, mesh: null, i }));
	const count = game._malloc(4), list = (f, ...a) => { const p = f(...a, count) >> 2; return game.HEAPF32.slice(p, p + game.getValue(count, 'i32')); };
	// The sky: stars and the Earth over the moon, a huge low sun over the canyon, clouds by day. It follows the page's own sky colour, so it changes with it.
	const sky = new THREE.Group(), plain = o => new THREE.MeshBasicMaterial({ fog: false, transparent: true, opacity: 0, depthWrite: false, ...o }), rnd = (i, s) => { const v = Math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - Math.floor(v); }; scene.add(sky);
	const add = (g, m, order) => { const o = new THREE.Mesh(g, m); o.renderOrder = order; o.frustumCulled = false; sky.add(o); return o; };
	const at = (turn, up, far) => new THREE.Vector3(Math.cos(turn) * Math.cos(up) * far, Math.sin(up) * far, Math.sin(turn) * Math.cos(up) * far);
	const starAt = new Float32Array(700 * 3); for (let i = 0; i < 700; ++i) at(rnd(i, 1) * 6.283, .02 + 1.3 * rnd(i, 2) ** 1.6, 800).toArray(starAt, i * 3);
	const starShape = new THREE.BufferGeometry(); starShape.setAttribute('position', new THREE.BufferAttribute(starAt, 3)); const stars = new THREE.Points(starShape, new THREE.PointsMaterial({ color: 0xfff6d8, size: 3.2, sizeAttenuation: false, fog: false, transparent: true, opacity: 0, depthWrite: false })); stars.renderOrder = -9; stars.frustumCulled = false; sky.add(stars);
	const ball = new THREE.IcosahedronGeometry(62, 5), paint = new Float32Array(ball.attributes.position.count * 3); { const p = ball.attributes.position, c = new THREE.Color(), light = new THREE.Vector3(-.6, .5, .3).normalize(), n = new THREE.Vector3(); for (let i = 0; i < p.count; i += 3) { n.set(0, 0, 0); for (let k = 0; k < 3; ++k) n.add(new THREE.Vector3().fromBufferAttribute(p, i + k)); n.normalize(); const land = Math.sin(n.x * 4.1 + 1) + Math.sin(n.y * 5.3 + n.x * 2) + Math.sin(n.z * 4.7 + n.y * 3); c.set(Math.abs(n.y) > .86 ? 0xf4fbff : land > .75 ? 0x58b84a : 0x2a86d8).multiplyScalar(.5 + .6 * Math.max(0, n.dot(light))); for (let k = 0; k < 3; ++k) c.toArray(paint, (i + k) * 3); } } ball.setAttribute('color', new THREE.BufferAttribute(paint, 3));
	const earths = [0, 1, 2].map(i => { const e = add(ball, plain({ vertexColors: true, depthWrite: true }), -8); e.position.copy(at(.5 + i * 2.094, .15, 640)); e.scale.setScalar([1.5, .4, .8][i]); return e; }), suns = [0, 1].map(i => { const s = add(new THREE.CircleGeometry(95 + i * 22, 40), plain({ color: i ? 0xffb56b : 0xfff0c0 }), -9 - i); s.position.copy(at(-.6, .1, 780 + i)); return s; });
	const puff = new THREE.IcosahedronGeometry(1, 1), clouds = new THREE.InstancedMesh(puff, plain({ color: 0xffffff, depthWrite: true }), 14 * 5); clouds.renderOrder = -7; clouds.frustumCulled = false; sky.add(clouds);
	for (let i = 0; i < 14; ++i) for (let k = 0; k < 5; ++k) { const p = at(i / 14 * 6.283 + rnd(i, 3) * .3 + (k - 2) * .035, .10 + .16 * rnd(i, 4), 700), s = (k === 2 ? 26 : 13 + 9 * rnd(i * 5 + k, 5)) * (.7 + .6 * rnd(i, 6)); O.position.copy(p); O.quaternion.identity(); O.scale.set(s, s * .55, s); O.updateMatrix(); clouds.setMatrixAt(i * 5 + k, O.matrix); }
	function weather(cx, cy) {
		const b = scene.background; if (!b?.isColor) return; const light = b.r * .3 + b.g * .6 + b.b * .1, night = Math.min(1, Math.max(0, (.22 - light) / .15)), dusk = Math.min(1, Math.max(0, (b.r - b.b * 1.7) / .35)) * (1 - night), day = Math.max(0, 1 - night - dusk * .6);
		sky.position.set(cy / 100, 0, -cx / 100); stars.material.opacity = night; for (const e of earths) { e.material.opacity = night; e.visible = night > .01; } suns[0].material.opacity = dusk; suns[1].material.opacity = dusk * .5; for (const s of suns) { s.visible = dusk > .01; s.lookAt(sky.position); } clouds.material.opacity = day * .85; clouds.visible = day > .01; stars.visible = night > .01;
	}
	let stale = true, centre = [1e9, 1e9];

	function stand(t, k, turn) {
		O.position.set(t.oy + t.a[k + 2] / 100, t.a[k + 3] / 100, -(t.ox + t.a[k + 1] / 100)); O.quaternion.setFromAxisAngle(UP, -t.a[k + 4] * Math.PI / 180); if (turn) O.quaternion.premultiply(turn); O.scale.setScalar(t.a[k + 5]); O.updateMatrix(); return O.matrix;
	}
	function tile(x, y) {
		const a = list(trip.land, x, y), pos = new Float32Array(33 * 33 * 3), col = new Float32Array(33 * 33 * 3), g = new THREE.BufferGeometry();
		for (let j = 0; j < 33; ++j) for (let i = 0; i < 33; ++i) { const k = j * 33 + i; pos.set([j * 3, a[k * 4] / 100, -i * 3], k * 3); col.set([linear(a[k * 4 + 1]), linear(a[k * 4 + 2]), linear(a[k * 4 + 3])], k * 3); }
		g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setAttribute('road', new THREE.BufferAttribute(trip.roads ? list(trip.roads, x, y) : new Float32Array(33 * 33 * 2), 2)); g.setIndex(corners); g.computeVertexNormals();
		const m = new THREE.Mesh(g, ground); m.receiveShadow = true; m.position.set(y * 96, 0, -x * 96); group.add(m);
		const h = trip.humps ? list(trip.humps, x, y) : []; let hump = null;
		let pool = null; const part = (from, to, mat) => {
			const n = to - from, hp = new Float32Array(n * 3), hc = new Float32Array(n * 3), deep = new Float32Array(n), hg = new THREE.BufferGeometry(); if (!n) return null;
			for (let i = 0; i < n; ++i) { const k = (from + i) * 7; hp.set([h[k + 1] / 100, h[k + 2] / 100, -h[k] / 100], i * 3); hc.set([linear(h[k + 3]), linear(h[k + 4]), linear(h[k + 5])], i * 3); deep[i] = h[k + 6] * 255 / 70 - 1.2; }
			hg.setAttribute('position', new THREE.BufferAttribute(hp, 3)); hg.setAttribute('color', new THREE.BufferAttribute(hc, 3)); if (mat === water) hg.setAttribute('deep', new THREE.BufferAttribute(deep, 1)); hg.computeVertexNormals(); const o = new THREE.Mesh(hg, mat); o.receiveShadow = true; group.add(o); return o;
		};
		if (h.length) { let n = 0; while (n * 7 < h.length && h[n * 7 + 6] === 1) ++n; hump = part(0, n, skin); pool = part(n, h.length / 7, water); }
		// Six numbers for each thing: model, place on the tile, turn and size. Its place in this list is its number for the ones that fall.
		return { x, y, ox: x * 96, oy: y * 96, m, hump, pool, a: a.slice(4356), at: [], down: new Map() };
	}
	function plant() {
		stale = false; const use = models.map(() => []);
		for (const t of tiles.values()) { const d = Math.max(Math.abs(t.x - centre[0]), Math.abs(t.y - centre[1])); for (let k = 0; k < t.a.length; k += 6) if (d <= models[t.a[k]].reach) use[t.a[k]].push(t, k); t.at.length = 0; }
		for (const m of models) {
			const u = use[m.i], n = u.length / 2; if (!n) { if (m.mesh) m.mesh.count = 0; continue; }
			m.shape ??= shape(m.i); if (!m.shape) continue;
			if (!m.mesh || m.mesh.instanceMatrix.count < n) { if (m.mesh) { group.remove(m.mesh); m.mesh.dispose(); } m.mesh = new THREE.InstancedMesh(m.shape, solid, Math.ceil(n * 1.4) + 8); m.mesh.frustumCulled = false; m.mesh.castShadow = m.kind !== 'Field' && m.kind !== 'Tuft'; m.mesh.receiveShadow = m.kind === 'Big'; group.add(m.mesh); }
			for (let i = 0; i < n; ++i) { const t = u[i * 2], k = u[i * 2 + 1]; t.at[k / 6] = i; m.mesh.setMatrixAt(i, stand(t, k, t.down.get(k / 6))); }
			m.mesh.count = n; m.mesh.instanceMatrix.needsUpdate = true;
		}
	}
	const drop = t => { for (const m of [t.m, t.hump, t.pool]) if (m) { group.remove(m); m.geometry.dispose(); } };
	/** Makes the land around a place, given in the game's cm: one tile for each picture, or all at once. */
	function follow(cx, cy, all) {
		weather(cx, cy); clock.value = performance.now() / 1000 % 1000; { const h = trip.head() >> 2; if (h) eye.value.set(game.HEAPF32[h + 8] / 100, game.HEAPF32[h + 9] / 100 + .6, -game.HEAPF32[h + 7] / 100); }
		const X = Math.floor(cx / 9600), Y = Math.floor(cy / 9600); if (X !== centre[0] || Y !== centre[1]) { centre = [X, Y]; stale = true; }
		for (const [k, t] of tiles) if (Math.max(Math.abs(t.x - X), Math.abs(t.y - Y)) > RADIUS + 1) { drop(t); tiles.delete(k); }
		let made = 0;
		for (let r = 0; r <= RADIUS && (all || !made); ++r) for (let y = -r; y <= r && (all || !made); ++y) for (let x = -r; x <= r && (all || !made); ++x) { if (Math.max(Math.abs(x), Math.abs(y)) !== r) continue; const k = `${X + x},${Y + y}`; if (!tiles.has(k)) { tiles.set(k, tile(X + x, Y + y)); ++made; stale = true; } }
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
	function clear() { for (const t of tiles.values()) drop(t); tiles.clear(); for (const s of sights.values()) group.remove(s); sights.clear(); stale = true; centre = [1e9, 1e9]; }
	// What the game moves over the land or puts on it for a while, by the model's name: gates, an avalanche, the ice cube. They cast shadows and get no holes.
	const props = new Map(index.flatMap(([name, kind, , n], i) => kind === 'Prop' && n ? [[name, { i, mesh: null, used: 0 }]] : []));
	const prop = {
		has: name => props.has(name), begin() { for (const p of props.values()) p.used = 0; },
		add(name, o) { const p = props.get(name); if (!p.mesh) { p.mesh = new THREE.InstancedMesh(shape(p.i), solid, 64); p.mesh.frustumCulled = false; p.mesh.castShadow = true; scene.add(p.mesh); } if (p.used >= 64) return; o.updateMatrix(); p.mesh.setMatrixAt(p.used++, o.matrix); },
		end() { for (const p of props.values()) if (p.mesh) { p.mesh.count = p.used; p.mesh.instanceMatrix.needsUpdate = true; } },
	};
	return { follow, clear, mark, tiles, sights, prop };
}
