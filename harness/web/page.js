// Draws Road Trip in the browser. The game runs in trip.wasm and is the real one: driving, crowd, weapons, upgrades. Only the pictures here are simple.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

const Q = new URLSearchParams(location.search), $ = id => document.getElementById(id);
const get = async (name, how) => how === 'json' ? JSON.parse(new TextDecoder().decode(await window.FILES(name))) : window.FILES(name);

// ---- the game's axes: x ahead, y right, z up, in cm. Here: x right, y up, -z ahead, in m.
const place = (o, a, i) => o.position.set(a[i + 1] / 100, a[i + 2] / 100, -a[i] / 100);
const turn = (o, a, i) => o.quaternion.set(-a[i + 1], -a[i + 2], a[i], a[i + 3]);

const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: Q.has('film') });
renderer.setPixelRatio(Math.min(devicePixelRatio, 1.5)); renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
$('view').append(renderer.domElement);
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(60, 16 / 9, .2, 900);
const sun = new THREE.DirectionalLight(0xfff0d8, 2.6), sky = new THREE.HemisphereLight(0xbfe3ff, 0xd8a56a, 1.5);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 220 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .05;
scene.add(sun, sun.target, sky); scene.fog = new THREE.Fog(0x9fd8f0, 90, 380); scene.background = new THREE.Color(0x9fd8f0);
const fit = () => { renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); $('hud').style.fontSize = Math.max(9, Math.min(innerWidth / 1920, innerHeight / 1080) * 24) + 'px'; };
addEventListener('resize', fit); fit();
// Sky and light of each land: sky, light from the sky, light from the ground, sun, how strong it is.
const AIR = [[0x9fd8f0, 0xbfe3ff, 0xd8a56a, 0xfff0d8, 2.6], [0x1a1530, 0x8f86c8, 0x5a5078, 0xe8e4ff, 2.4], [0xf6b483, 0xffd9b0, 0xa04a2c, 0xffd9a8, 2.6], [0xa9cfd8, 0xcfeaf0, 0x54786a, 0xf4fbff, 2.0], [0x8ecbe8, 0xcfeaff, 0xa97251, 0xfff4e0, 2.6], [0xf3d79a, 0xfff0c8, 0x7b8a3c, 0xffe2a0, 2.6], [0xb9c4d0, 0xe0e8f2, 0x666f7c, 0xffffff, 2.0], [0xd5ebfb, 0xe8f6ff, 0x9fc0dc, 0xffffff, 2.3]].map(r => r.map((v, i) => i < 4 ? new THREE.Color(v) : v));

// ---- models
const [bin, info, palm, jpg, glb, arms, armory] = await Promise.all([get('crowd.bin'), get('crowd.json', 'json'), get('palm.json', 'json'), get('crowd.jpg'), get('buggy.glb'), get('weapons.bin'), get('weapons.json', 'json')]);
const skin = new THREE.Texture(await createImageBitmap(new Blob([jpg], { type: 'image/jpeg' }), { imageOrientation: 'flipY' })); skin.flipY = false; skin.colorSpace = THREE.SRGBColorSpace; skin.needsUpdate = true;
const MOST = 1600, crowd = info.looks.map(l => {
	const n = l.corners, F = info.frames, W = 1024, rows = Math.ceil(n * F / W), p = new Float32Array(W * rows * 4), q = new Float32Array(W * rows * 4);
	const uv = new Float32Array(bin.slice(l.at, l.at + n * 8)), P = new Int16Array(bin.slice(l.at + n * 8, l.at + n * 8 + n * F * 6)), N = new Int8Array(bin.slice(l.at + n * 8 + n * F * 6, l.at + n * 8 + n * F * 9));
	for (let i = 0; i < n * F; ++i) { p[i * 4] = P[i * 3] * info.scale; p[i * 4 + 1] = P[i * 3 + 2] * info.scale; p[i * 4 + 2] = -P[i * 3 + 1] * info.scale; q[i * 4] = N[i * 3] / 127; q[i * 4 + 1] = N[i * 3 + 2] / 127; q[i * 4 + 2] = -N[i * 3 + 1] / 127; }
	const tex = a => { const t = new THREE.DataTexture(a, W, rows, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; };
	const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
	const pose = new THREE.InstancedBufferAttribute(new Float32Array(MOST * 2), 2); pose.setUsage(THREE.DynamicDrawUsage); g.setAttribute('pose', pose);
	const uniforms = { P: { value: tex(p) }, N: { value: tex(q) }, Corners: { value: n } };
	const patch = s => {
		Object.assign(s.uniforms, uniforms);
		s.vertexShader = 'uniform highp sampler2D P, N; uniform int Corners; attribute vec2 pose; varying float vFlash;\nvec3 At(highp sampler2D T, float f) { int i = int(f) * Corners + gl_VertexID; return texelFetch(T, ivec2(i % 1024, i / 1024), 0).xyz; }\n' + s.vertexShader
			.replace('#include <beginnormal_vertex>', 'vec3 objectNormal = At(N, pose.x);').replace('#include <begin_vertex>', 'vec3 transformed = At(P, pose.x); vFlash = pose.y;');
		s.fragmentShader = 'varying float vFlash;\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.), clamp(vFlash, 0., 1.) * .85);');
	};
	const mat = new THREE.MeshLambertMaterial({ map: skin }); mat.onBeforeCompile = patch;
	const m = new THREE.InstancedMesh(g, mat, MOST); m.frustumCulled = false; m.castShadow = true; m.customDepthMaterial = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); m.customDepthMaterial.onBeforeCompile = patch; m.count = 0; scene.add(m); return m;
});
const car = new THREE.Group(), wheels = []; scene.add(car);
{
	const g = await new GLTFLoader().parseAsync(glb, ''); g.scene.rotation.y = Math.PI; car.add(g.scene);
	g.scene.traverse(o => { if (o.isMesh) o.castShadow = true; if (/^Wheel_/.test(o.name) && !/^Wheel_/.test(o.parent.name)) wheels.push(o); });
	for (const w of wheels) w.userData.y = w.position.y;
}
const many = (g, m, n) => { const o = new THREE.InstancedMesh(g, m, n); o.count = 0; o.frustumCulled = false; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); scene.add(o); return o; };
const lit = (c, x) => new THREE.MeshLambertMaterial({ color: c, ...x }), glow = (c, x) => new THREE.MeshBasicMaterial({ color: c, ...x });
const starShape = new THREE.Shape(); for (let i = 0; i < 10; ++i) { const a = i * Math.PI / 5, r = i % 2 ? .45 : 1; starShape[i ? 'lineTo' : 'moveTo'](Math.sin(a) * r, Math.cos(a) * r); }
const stars = many(new THREE.ExtrudeGeometry(starShape, { depth: .3, bevelEnabled: false }), glow(0xffc928), 1500), chests = many(new THREE.BoxGeometry(1, .7, .7), lit(0xffffff), 40), drops = many(new THREE.IcosahedronGeometry(.5, 1), glow(0x5cc8ff), 800),
	rings = many(new THREE.RingGeometry(.9, 1, 48).rotateX(-Math.PI / 2), glow(0xffffff, { transparent: true, opacity: .8, side: THREE.DoubleSide, depthWrite: false }), 60), puffs = many(new THREE.IcosahedronGeometry(.5, 1), lit(0xffffff, { transparent: true, opacity: .16, depthWrite: false }), 1500),
	marks = many(new THREE.ConeGeometry(.35, .8, 4).rotateX(Math.PI), glow(0xffffff), 60);
const shapes = {}, SHAPE = [[/Sphere|Ball|Coconut|Bubble|Drop|Glob|Orb|Puff|Meteor/i, () => new THREE.IcosahedronGeometry(.5, 2)], [/Cylinder|Ring|Wave|Pool|Slick|Ripple|Trail/i, () => new THREE.CylinderGeometry(.5, .5, .3, 20)], [/Cone|Flame|Tornado/i, () => new THREE.ConeGeometry(.5, 1, 12)], [/Plane/i, () => new THREE.CircleGeometry(.5, 24).rotateX(-Math.PI / 2)], [/./, () => new THREE.BoxGeometry(.5, .5, .5)]];
// The weapons' own models, standing still. The engine's plain shapes are dust, drops and soft shadows.
const armed = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side: THREE.DoubleSide }), PLAIN = { Sphere: lit(0xfff3dc, { transparent: true, opacity: .3, depthWrite: false }), Plane: glow(0x221a30, { transparent: true, opacity: .16, depthWrite: false }) };
function model(name) {
	const [at, n, size] = armory[name], p = new Int16Array(arms, at, n * 3), c = new Uint8Array(arms, at + n * 6, n * 3), pos = new Float32Array(n * 3), col = new Float32Array(n * 3), g = new THREE.BufferGeometry();
	for (let i = 0; i < n * 3; ++i) { pos[i] = p[i] * size / 32767; const v = c[i] / 255; col[i] = v < .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }
	g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}
const shapeOf = name => { if (!armory[name]) return many(SHAPE.find(x => x[0].test(name))[1](), PLAIN[name] || lit(paint(name), { side: THREE.DoubleSide }), 300); const o = many(model(name), armed, 300); o.castShadow = true; return o; };
const paint = n => new THREE.Color().setHSL([...n].reduce((h, c) => (h * 31 + c.charCodeAt(0)) % 997, 7) / 997, .75, .55);

// ---- the land
const tiles = new Map(), ground = new THREE.MeshLambertMaterial({ vertexColors: true }), index = [];
for (let y = 0; y < 32; ++y) for (let x = 0; x < 32; ++x) { const a = y * 33 + x; index.push(a, a + 33, a + 1, a + 1, a + 33, a + 34); }
const palmShape = new THREE.BufferGeometry(); palmShape.setAttribute('position', new THREE.Float32BufferAttribute(palm.p, 3)); palmShape.setAttribute('color', new THREE.Float32BufferAttribute(palm.c, 3)); palmShape.computeVertexNormals();
const cheese = new THREE.ConeGeometry(.75, 1, 5, 1).translate(0, .5, 0), pine = new THREE.ConeGeometry(.3, 1, 7).translate(0, .5, 0), post = new THREE.BoxGeometry(.18, 1, .18).translate(0, .5, 0);
const PLANT = [[palmShape, new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide })], [cheese, lit(0xf6c944, { flatShading: true })], [post, lit(0x4e7d46)], [pine, lit(0x7aa36a)], [post, lit(0xe07b39)], [post, lit(0xd8b23a)], [new THREE.ConeGeometry(.35, 1, 10).translate(0, .5, 0), lit(0xff7a1a)], [pine, lit(0x3f7a5c)]];
function tile(x, y) {
	const n = game._malloc(4), p = trip.land(x, y, n) >> 2, a = game.HEAPF32.slice(p, p + game.getValue(n, 'i32')); game._free(n);
	const pos = new Float32Array(33 * 33 * 3), col = new Float32Array(33 * 33 * 3), group = new THREE.Group();
	for (let j = 0; j < 33; ++j) for (let i = 0; i < 33; ++i) { const k = j * 33 + i; pos.set([j * 3, a[k * 4] / 100, -i * 3], k * 3); col.set([a[k * 4 + 1], a[k * 4 + 2], a[k * 4 + 3]], k * 3); }
	const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setIndex(index); g.computeVertexNormals();
	const m = new THREE.Mesh(g, ground); m.receiveShadow = true; group.position.set(y * 96, 0, -x * 96); group.add(m);
	const zone = a[4356], count = (a.length - 4357) / 4, [shape, mat] = PLANT[zone] || PLANT[0], plants = new THREE.InstancedMesh(shape, mat, Math.max(1, count)), o = new THREE.Object3D(); plants.castShadow = true;
	for (let i = 0; i < count; ++i) { const [px, py, size, yaw] = a.slice(4357 + i * 4, 4361 + i * 4), I = Math.round((px - x * 9600) / 300), J = Math.round((py - y * 9600) / 300); o.position.set(J * 3, a[(J * 33 + I) * 4] / 100 - .15, -I * 3); o.rotation.y = yaw; o.scale.setScalar(size); o.updateMatrix(); plants.setMatrixAt(i, o.matrix); }
	plants.count = count; plants.computeBoundingSphere(); group.add(plants); scene.add(group); return group;
}
function follow(cx, cy, all) {
	const X = Math.floor(cx / 9600), Y = Math.floor(cy / 9600); let made = 0;
	for (const [k, g] of tiles) { const [x, y] = k.split(',').map(Number); if (Math.max(Math.abs(x - X), Math.abs(y - Y)) > 5) { scene.remove(g); g.children[0].geometry.dispose(); g.children[1].dispose(); tiles.delete(k); } }
	for (let r = 0; r <= 4; ++r) for (let y = -r; y <= r; ++y) for (let x = -r; x <= r; ++x) { if (Math.max(Math.abs(x), Math.abs(y)) !== r) continue; const k = `${X + x},${Y + y}`; if (!tiles.has(k)) { if (!all && made >= 1) return; tiles.set(k, tile(X + x, Y + y)); ++made; } }
}

// ---- the game
const wasm = await get('trip.wasm'), game = await window.Trip({ wasmBinary: wasm, print: t => console.log(t), printErr: t => console.warn(t) }), N = 'number', trip = {};
for (const [n, r, a] of [['open', N, [N, N]], ['step', N, [N, N, N, N, N]], ['key', N, ['string']], ['do', null, [N, N]], ['set', null, [N, N]], ['head', N, []], ['people', N, [N]], ['things', N, [N]], ['bits', N, [N]], ['land', N, [N, N, N]], ['text', 'string', []], ['names', N, []], ['name', 'string', [N]], ['robot', null, [N]]]) if (game['_trip_' + n]) trip[n] = game.cwrap('trip_' + n, r, a);
const num = game._malloc(4), list = (f, w) => { const p = f(num) >> 2, n = game.getValue(num, 'i32'); return [game.HEAPF32.subarray(p, p + n * w), n]; };
let seed = +(Q.get('seed') || 1 + Math.floor(Math.random() * 9999)), alive = false, robot = Q.has('auto'), all = Q.has('all') ? 0 : 1, T = null, names = [];
const SETS = [['How many surfers', 0, 1, .25, 4, .25], ['How fast they run', 1, 1, .4, 3, .1], ['How fast you level up', 2, 1, .5, 4, .25], ['Seconds between crossing waves', 3, 13, 4, 40, 1], ['XP for clean landings', 4, 1, 0, 4, .25], ['How fast the big ones get tougher', 9, 1, 0, 4, .25], ['Boss health', 10, 1, .25, 4, .25], ['Seconds between bosses', 7, 180, 20, 300, 10]];
function start() {
	for (const g of tiles.values()) scene.remove(g); tiles.clear(); names = [];
	alive = !!trip.open(seed, all); if (robot && trip.robot) trip.robot(1);
	for (const s of SETS) trip.set(s[1], s[6] ?? s[2]);
	$('seed').textContent = seed; if (!alive) $('wait').textContent = 'The trip could not start.';
}
const held = new Set(), press = { ArrowLeft: 'Left', ArrowRight: 'Right', Enter: 'Enter', KeyP: 'P', Digit1: 'One', Digit2: 'Two', Digit3: 'Three', Digit4: 'Four', Escape: 'Escape', KeyR: 'R' };
function again() { seed = 1 + Math.floor(Math.random() * 9999); start(); }
addEventListener('keydown', e => {
	if (e.code === 'F1' || e.code === 'KeyM') { $('try').hidden = !$('try').hidden; e.preventDefault(); return; }
	if (['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Tab'].includes(e.code)) e.preventDefault();
	if (e.repeat) return; held.add(e.code);
	if (T?.over && ['Enter', 'KeyR'].includes(e.code)) return again();
	if ((T?.paused || T?.finish) && e.code === 'KeyR') return again();
	let k = press[e.code]; if (T?.deck) { if (e.code === 'KeyA') k = 'Left'; if (e.code === 'KeyD') k = 'Right'; if (e.code === 'Space') k = 'Enter'; }
	if (k === 'Escape' && (T?.paused || T?.over || T?.finish)) k = T.paused ? 'Enter' : null;
	if (k && k !== 'R') trip.key(k);
});
addEventListener('keyup', e => held.delete(e.code)); addEventListener('blur', () => held.clear());
const pads = [];
function input() {
	const on = (...k) => k.some(x => held.has(x)); let gas = on('KeyW', 'ArrowUp') - on('KeyS', 'ArrowDown'), steer = on('KeyD', 'ArrowRight') - on('KeyA', 'ArrowLeft'), boost = on('ShiftLeft', 'ShiftRight'), drift = on('Space');
	const pad = [...(navigator.getGamepads?.() || [])].find(p => p?.connected);
	if (pad) {
		const b = i => pad.buttons[i]?.value || 0, x = Math.abs(pad.axes[0]) > .12 ? pad.axes[0] : 0; if (!gas) gas = b(7) - b(6); if (!steer) steer = x; boost ||= b(0) > .5; drift ||= b(1) > .5;
		for (const [i, k] of [[0, 'Enter'], [14, 'Left'], [15, 'Right'], [2, 'P'], [9, 'Escape']]) { const d = b(i) > .5; if (d && !pads[i] && (i !== 0 || T?.deck || T?.over || T?.paused || T?.finish)) T?.over && i === 0 ? again() : trip.key(k === 'Escape' && T?.paused ? 'Enter' : k); pads[i] = d; }
	}
	return [gas, steer, +boost, +drift];
}

const O = new THREE.Object3D(), C = new THREE.Color(), V = info.moves;
O.rotation.order = 'YXZ';
function show(dt) {
	const h = trip.head() >> 2, H = game.HEAPF32.slice(h, h + 15); follow(H[7], H[8], Q.has('film'));
	place(camera, H, 0); turn(camera, H, 3); camera.fov = 2 * Math.atan(Math.tan(H[14] * Math.PI / 360) * 9 / 16) * 180 / Math.PI; camera.updateProjectionMatrix();
	place(car, H, 7); turn(car, H, 10); const spin = (T?.kmh || 0) / 3.6 / .5 * dt; for (const w of wheels) w.rotation.x += spin;
	sun.position.copy(car.position).add(new THREE.Vector3(-38, 70, 30)); sun.target.position.copy(car.position);
	const A = AIR[T?.zone || 0], k = 1 - Math.exp(-dt * 1.2); scene.background.lerp(A[0], k); scene.fog.color.copy(scene.background); sky.color.lerp(A[1], k); sky.groundColor.lerp(A[2], k); sun.color.lerp(A[3], k); sun.intensity += (A[4] - sun.intensity) * k;
	// surfers
	const [P, n] = list(trip.people, 12), used = crowd.map(() => 0); let m = 0;
	for (let i = 0; i < n; ++i) {
		const a = i * 12, id = P[a + 11], look = id % 6, g = crowd[look]; if (used[look] >= MOST) continue;
		const mood = P[a + 10], dead = P[a + 9] < 8, size = P[a + 6] / 1.8, sort = P[a + 7], phase = (T.time * 1.5 + id * .37) % 1;
		const [from, len] = dead || mood === MOODS.Fly || mood === MOODS.Slide ? V.Wipeout_A : mood === MOODS.GetUp ? V.GetUp : sort === 1 ? V.Ride : V.Run;
		place(O, P, a); O.rotation.set(P[a + 4] * Math.PI / 180, Math.PI - P[a + 3] * Math.PI / 180 - P[a + 5] * Math.PI / 180, 0); O.scale.setScalar(size); O.updateMatrix(); g.setMatrixAt(used[look], O.matrix);
		g.geometry.attributes.pose.setXY(used[look]++, from + Math.floor(phase * len), P[a + 8]);
		if (sort >= 2 && !dead && m < 60) { O.position.y += 2.5 * size + .3 * Math.sin(T.time * 5); O.rotation.set(0, T.time * 3, 0); O.scale.setScalar(sort === 5 ? 2.4 : 1); O.updateMatrix(); marks.setMatrixAt(m, O.matrix); marks.setColorAt(m++, C.set([0, 0, 0xff5a36, 0xffc928, 0x46e07a, 0xff2020][sort])); }
	}
	crowd.forEach((g, i) => { g.count = used[i]; g.instanceMatrix.needsUpdate = true; g.geometry.attributes.pose.needsUpdate = true; }); marks.count = m; marks.instanceMatrix.needsUpdate = true; if (marks.instanceColor) marks.instanceColor.needsUpdate = true;
	// stars, chests, water, rings, dust
	const [B, bn] = list(trip.bits, 8), sets = [stars, chests, chests, drops, rings, puffs], c = new Map(sets.map(s => [s, 0]));
	for (let i = 0; i < bn; ++i) {
		const a = i * 8, kind = B[a], s = sets[kind], at = c.get(s); if (at >= s.instanceMatrix.count) continue; c.set(s, at + 1);
		place(O, B, a + 1); O.rotation.set(0, kind < 3 ? T.time * (kind ? 0 : 3) + i : 0, 0); O.scale.setScalar(B[a + 4] / 100); if (kind === 0) { O.scale.multiplyScalar(.6); O.position.y += .5; } if (kind === 4) O.position.y += .4; if (kind === 1 || kind === 2) O.position.y += .5; O.updateMatrix(); s.setMatrixAt(at, O.matrix);
		if (kind) s.setColorAt(at, kind === 2 ? C.set(0xffc928) : kind === 1 ? C.set(0xb5642c) : C.setRGB(B[a + 5], B[a + 6], B[a + 7]));
	}
	for (const [s, v] of c) { s.count = v; s.instanceMatrix.needsUpdate = true; if (s.instanceColor) s.instanceColor.needsUpdate = true; }
	// whatever the game draws itself
	const [G, gn] = list(trip.things, 11), t = {}; while (names.length < trip.names()) names.push(trip.name(names.length));
	for (let i = 0; i < gn; ++i) {
		const a = i * 11, name = names[G[a]]; if (/^(Body|Wheel|Caliper|Cage|Surfboard|Driver|Hood|Steer|Shock|Spring|Axle|Link|Shaft|Item_|Burp_)/.test(name)) continue;
		const s = shapes[name] ??= shapeOf(name), at = t[name] || 0; if (at >= 300) continue; t[name] = at + 1;
		place(O, G, a + 1); turn(O, G, a + 4); O.scale.set(G[a + 9], G[a + 10], G[a + 8]); if (name === 'Squashed') O.scale.y *= .08; O.updateMatrix(); s.setMatrixAt(at, O.matrix);
	}
	for (const n in shapes) { shapes[n].count = t[n] || 0; shapes[n].instanceMatrix.needsUpdate = true; }
	renderer.render(scene, camera);
}
const MOODS = { Slide: 6, GetUp: 7, Fly: 8 };

const two = s => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`, esc = s => String(s).replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]); let deck = '';
function hud() {
	$('level').textContent = `Level ${T.level}`; $('xp').style.width = Math.min(100, 100 * T.xp / T.need) + '%'; $('land').textContent = T.land; $('next').textContent = T.next; $('clock').textContent = two(T.time); $('kills').textContent = `${T.kills} KOs`; $('kmh').textContent = `${Math.round(T.kmh)} km/h`;
	$('health').style.width = 100 * T.health + '%'; $('health').style.background = T.health < .35 ? '#ff4b3a' : '#59d66b'; $('boost').style.width = 100 * T.boost + '%'; $('chain').textContent = T.chain ? `${T.chain} × land clean to bank it` : ''; $('say').textContent = T.say || ''; $('has').innerHTML = (T.has || []).map(h => `<span>${esc(h)}</span>`).join('');
	$('goal').textContent = `${T.bosses} of ${T.goal} bosses · ${T.alive} surfers`; $('boss').hidden = !T.boss; if (T.boss) { $('bossName').textContent = T.boss; $('bossBar').style.width = 100 * T.bossHealth + '%'; }
	const d = T.deck ? `<h1>${esc(T.cards)}</h1><div class="row">${T.deck.map((c, i) => `<button data-i="${i}" class="${i === T.picked ? 'on' : ''}"><small>${esc(c[2])}</small><b>${esc(c[0])}</b><span>${esc(c[1])}</span><i>${i + 1}</i></button>`).join('')}</div><p>Number to take, or arrows and Enter. P holds one for next time.</p>`
		: T.over ? `<h1>Wiped out!</h1><p>${two(T.time)} · ${T.kills} KOs · level ${T.level}</p><p><b>Enter</b> for a new trip</p>` : T.finish ? `<h1>Road trip complete!</h1><p>${two(T.time)} · ${T.kills} KOs</p><p><b>Enter</b> drive forever · <b>R</b> new trip</p>` : T.paused ? '<h1>Pit stop</h1><p><b>Esc</b> go on · <b>R</b> new trip · <b>M</b> things to try</p>' : '';
	if (d !== deck) { deck = d; $('deck').innerHTML = d; $('deck').hidden = !d; }
}
$('deck').addEventListener('click', e => { const b = e.target.closest('button'); if (b) trip.key(['One', 'Two', 'Three', 'Four'][b.dataset.i]); });
$('try').innerHTML = '<h2>Things to try</h2>' + SETS.map((s, i) => `<label>${s[0]} <output>${s[2]}</output><input type="range" data-i="${i}" min="${s[3]}" max="${s[4]}" step="${s[5]}" value="${s[2]}"></label>`).join('') + '<div class="acts"><button data-do="0">Next level</button><button data-do="1">Crossing wave</button><button data-do="2">Prize</button><button data-do="3">Boss</button><button data-do="4,0">To the beach</button><button data-do="4,1">To the moon</button><button data-all>All eight lands</button><button data-reset>Reset</button></div><small>Trip <b id="seed"></b></small>';
$('try').addEventListener('input', e => { const s = SETS[e.target.dataset.i]; s[6] = +e.target.value; e.target.previousElementSibling.textContent = s[6]; trip.set(s[1], s[6]); });
$('try').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; b.blur(); if (b.dataset.do) { const [a, w] = b.dataset.do.split(',').map(Number); trip.do(a, w || 0); } else if ('all' in b.dataset) { all = all ? 0 : 1; b.textContent = all ? 'All eight lands' : 'Beach and moon'; again(); } else { for (const s of SETS) { s[6] = s[2]; trip.set(s[1], s[2]); } document.querySelectorAll('#try input').forEach(i => { i.value = SETS[i.dataset.i][2]; i.previousElementSibling.textContent = i.value; }); } });

start(); follow(0, 0, true); T = JSON.parse(trip.text()); $('wait').hidden = true;
function frame(dt, inp) { if (!alive) return false; alive = !!trip.step(dt, ...inp); if (!alive) return false; T = JSON.parse(trip.text()); hud(); show(dt); return true; }
let last = 0;
if (Q.has('film')) window.film = { step: (dt, inp) => frame(dt, inp || [0, 0, 0, 0]), text: () => T, trip, names: () => names, counts: () => Object.entries(shapes).map(([n, m]) => n + ':' + m.count + ':' + [...m.instanceMatrix.array.slice(0, 16)].map(v => v.toFixed(1)).join(',')).join('\n'), renderer };
else {
	// Nothing moves until the first key or click: a page inside another one gets no keys before that.
	let going = robot; const go = () => { going = true; $('wait').hidden = true; removeEventListener('keydown', go); removeEventListener('pointerdown', go); }; frame(.001, [0, 0, 0, 0]);
	if (!going) { $('wait').innerHTML = '<div><h1>Road Trip</h1><p>The land never ends and the crowd never stops.<br>Ram them, jump them, grab the stars and pick your upgrades.</p><p><b>W A S D</b> or arrows drive · <b>Shift</b> boost · <b>Space</b> drift<br><b>1 2 3</b> pick a card · <b>Esc</b> pause · <b>M</b> things to try</p><p class="go">Click or press any key to drive</p></div>'; $('wait').className = 'start'; $('wait').hidden = false; addEventListener('keydown', go); addEventListener('pointerdown', go); }
	requestAnimationFrame(function loop(t) { const dt = Math.min(.05, (t - last) / 1000 || .016); last = t; if (going) frame(dt, input()); requestAnimationFrame(loop); });
}
