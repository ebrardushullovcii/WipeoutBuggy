// Draws Road Trip in the browser. The game runs in trip.wasm and is the real one: driving, crowd, weapons, upgrades. Only the pictures here are simple.
import * as THREE from 'three';
import { makeLand } from './land.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { Actors } from './actors.js';
import { Sound } from './sound.js'; import { Screen } from './screen.js';

const Q = new URLSearchParams(location.search), $ = id => document.getElementById(id);
const get = async (name, how) => how === 'json' ? JSON.parse(new TextDecoder().decode(await window.FILES(name))) : window.FILES(name);

// ---- the game's axes: x ahead, y right, z up, in cm. Here: x right, y up, -z ahead, in m.
const place = (o, a, i) => o.position.set(a[i + 1] / 100, a[i + 2] / 100, -a[i] / 100);
const turn = (o, a, i) => o.quaternion.set(-a[i + 1], -a[i + 2], a[i], a[i + 3]);

const touch = Q.has('touch') || matchMedia('(pointer: coarse)').matches && !matchMedia('(any-pointer: fine)').matches; if (touch) document.body.classList.add('touch');
const renderer = new THREE.WebGLRenderer({ antialias: !touch, preserveDrawingBuffer: Q.has('film') });
// Finer than the screen where the graphics card can take it: fine edges stay calm. The loop at the end goes down when it can't.
let fine = touch ? Math.min(devicePixelRatio, 1.25) : Math.min(2, Math.max(devicePixelRatio, 1) * 1.5); renderer.setPixelRatio(fine); renderer.shadowMap.enabled = !touch; renderer.shadowMap.type = THREE.PCFShadowMap;
$('view').append(renderer.domElement);
const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(60, 16 / 9, .2, 900);
const sun = new THREE.DirectionalLight(0xfff0d8, 2.6), sky = new THREE.HemisphereLight(0xbfe3ff, 0xd8a56a, 1.5);
sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -45, right: 45, top: 45, bottom: -45, near: 1, far: 220 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .05;
scene.add(sun, sun.target, sky); scene.fog = new THREE.Fog(0x9fd8f0, 90, 380); scene.background = new THREE.Color(0x9fd8f0);
const fit = () => { renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); const small = Math.min(innerWidth, innerHeight); document.documentElement.style.setProperty('--em', (touch ? Math.max(10, Math.min(18, small / 34)) : Math.max(9, Math.min(innerWidth / 1920, innerHeight / 1080) * 24)) + 'px'); };
addEventListener('resize', fit); fit();
// Sky and light of each land: sky, light from the sky, light from the ground, sun, how strong it is.
const AIR = [[0x9fd8f0, 0xbfe3ff, 0xd8a56a, 0xfff0d8, 2.6], [0x1a1530, 0x8f86c8, 0x5a5078, 0xe8e4ff, 2.4], [0xf6b483, 0xffd9b0, 0xa04a2c, 0xffd9a8, 2.6], [0xa9cfd8, 0xcfeaf0, 0x54786a, 0xf4fbff, 2.0], [0x8ecbe8, 0xcfeaff, 0xa97251, 0xfff4e0, 2.6], [0xf3d79a, 0xfff0c8, 0x7b8a3c, 0xffe2a0, 2.6], [0xb9c4d0, 0xe0e8f2, 0x666f7c, 0xffffff, 2.0], [0xd5ebfb, 0xe8f6ff, 0x9fc0dc, 0xffffff, 2.3], [0x54306e, 0xc8b0ff, 0x6a4a80, 0xffc8d4, 2.2], [0xf6c79a, 0xffe6c8, 0x8a7358, 0xffe0b8, 2.6], [0xf0c8b8, 0xfff0e0, 0x907a78, 0xffe8c8, 2.4]].map(r => r.map((v, i) => i < 4 ? new THREE.Color(v) : v));

// ---- models
const [buggy, bin, head, icons] = await Promise.all([get('car-Buggy.glb'), get('models.bin'), get('models.json', 'json'), get('icons.json', 'json')]);
const actors = new Actors(scene, bin, head); if (touch) actors.rough = 2.2;
const car = new THREE.Group(), carOf = new Map(), wheels = []; let carName = ''; scene.add(car);
async function show_car(name) {
	if (carName === name) return; carName = name;
	if (!carOf.has(name)) carOf.set(name, (async () => {
		const g = (await new GLTFLoader().parseAsync(name === 'Buggy' ? buggy : await get(`car-${name}.glb`), '')).scene, w = []; g.rotation.y = Math.PI;
		g.traverse(o => { if (o.isMesh) o.castShadow = true; if (/Wheel(_|$)/.test(o.name) && !/Wheel(_|$)/.test(o.parent.name)) { o.userData.y = o.position.y; o.userData.i = (o.position.z > 0 ? 0 : 2) + (o.position.x < 0 ? 1 : 0); o.rotation.order = 'YXZ'; w.push(o); } }); return [g, w];
	})().catch(() => { carOf.delete(name); return null; }));
	const got = await carOf.get(name); if (!got || carName !== name) return; car.clear(); car.add(got[0]); wheels.length = 0; wheels.push(...got[1]);
}
await show_car('Buggy');
const many = (g, m, n) => { const o = new THREE.InstancedMesh(g, m, n); o.count = 0; o.frustumCulled = false; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); scene.add(o); return o; };
const lit = (c, x) => new THREE.MeshLambertMaterial({ color: c, ...x }), glow = (c, x) => new THREE.MeshBasicMaterial({ color: c, ...x });
// a round, soft spot for dust, always turned to the camera
const soft = (() => { const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = c.height = 64; const g = x.createRadialGradient(32, 32, 0, 32, 32, 32); for (const [a, b] of [[0, .9], [.45, .6], [.8, .15], [1, 0]]) g.addColorStop(a, `rgba(255,255,255,${b})`); x.fillStyle = g; x.fillRect(0, 0, 64, 64); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })();
const starShape = new THREE.Shape(); for (let i = 0; i < 10; ++i) { const a = i * Math.PI / 5, r = i % 2 ? .45 : 1; starShape[i ? 'lineTo' : 'moveTo'](Math.sin(a) * r, Math.cos(a) * r); }
const stars = many(new THREE.ExtrudeGeometry(starShape, { depth: .3, bevelEnabled: false }), glow(0xffc928), 1500), chests = many(new THREE.BoxGeometry(1, .7, .7), lit(0xffffff), 40), drops = many(new THREE.IcosahedronGeometry(.5, 1), glow(0x5cc8ff), 800),
	rings = many(new THREE.RingGeometry(.9, 1, 48).rotateX(-Math.PI / 2), glow(0xffffff, { transparent: true, opacity: .8, side: THREE.DoubleSide, depthWrite: false }), 60), puffs = many(new THREE.PlaneGeometry(1.5, 1.5), glow(0xffffff, { map: soft, transparent: true, opacity: .38, depthWrite: false }), 1500),
	balls = many((() => { const g = new THREE.IcosahedronGeometry(.5, 3), p = g.attributes.position, c = new Float32Array(p.count * 3), v = new THREE.Vector3(), k = new THREE.Color(); for (let i = 0; i < p.count; i += 3) { v.set(0, 0, 0); for (let j = 0; j < 3; ++j) v.add(new THREE.Vector3().fromBufferAttribute(p, i + j)); v.normalize(); k.set(Math.abs(v.y) > .93 ? 0xffffff : [0xf0392b, 0xffffff, 0x2a86d8, 0xffffff, 0xffc21f, 0xffffff][Math.floor((Math.atan2(v.z, v.x) / Math.PI + 1) * 3) % 6]); for (let j = 0; j < 3; ++j) k.toArray(c, (i + j) * 3); } g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g; })(), lit(0xffffff, { vertexColors: true }), 60), coins = many(new THREE.CylinderGeometry(.5, .5, .12, 18).rotateX(Math.PI / 2), lit(0xffc21f, { emissive: 0x9a6200 }), 400), marks = many(new THREE.ConeGeometry(.35, .8, 4).rotateX(Math.PI), glow(0xffffff), 60);
// The engine's plain shapes come in any colour, as solid as the game says: puffs and drops, discs on the ground, and beams of water, light and lightning. Everything else without a model stays away.
const tinted = (g, x, n) => {
	const o = many(g, glow(0xffffff, { transparent: true, depthWrite: false, ...x }), n), solid = o.solid = new THREE.InstancedBufferAttribute(new Float32Array(n), 1); g.setAttribute('solid', solid); o.setColorAt(0, new THREE.Color()); o.instanceColor.setUsage(THREE.DynamicDrawUsage); solid.setUsage(THREE.DynamicDrawUsage);
	o.material.onBeforeCompile = s => { s.vertexShader = 'attribute float solid; varying float vSolid;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvSolid = solid;'); s.fragmentShader = 'varying float vSolid;\n' + s.fragmentShader.replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.a *= vSolid;'); }; return o;
};
const PLAIN = { Sphere: tinted(new THREE.PlaneGeometry(1.4, 1.4), { map: soft }, 1000), Cylinder: tinted(new THREE.CylinderGeometry(.5, .5, 1, 8, 1, true), {}, 400), Plane: tinted(new THREE.CircleGeometry(.5, 40).rotateX(-Math.PI / 2), { polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }, 600) }, missing = new Set();

// ---- the game
const wasm = await get('trip.wasm'), game = await window.Trip({ wasmBinary: wasm, print: t => console.log(t), printErr: t => console.warn(t) }), N = 'number', trip = {};
// One line each, so that branches that add one don't get in each other's way.
for (const [n, r, a] of [
	['open', N, [N, N]],
	['step', N, [N, N, N, N, N]],
	['key', N, ['string']],
	['do', null, [N, N]],
	['set', null, [N, N]],
	['head', N, []],
	['people', N, [N]],
	['things', N, [N]],
	['bits', N, [N]],
	['dangers', N, [N]],
	['land', N, [N, N, N]],
	['humps', N, [N, N, N]],
	['roads', N, [N, N, N]],
	['sights', N, [N]],
	['fell', N, [N]],
	['text', 'string', []], ['going', 'string', []],
	['names', N, []],
	['name', 'string', [N]],
	['robot', null, [N]],
	['sounds', 'string', []],
	['hum', N, [N, N]],
	['hits', N, [N]],
	['book', 'string', []],
	['pick', N, ['string', 'string']],
	['buy', N, ['string']],
	['send', null, ['string']],
	['keep', 'string', ['string', N]],
	['told', 'string', ['string']],
	['picture', null, ['string', 'number', 'number']], ['font', null, ['number', 'number', 'number', 'number']], ['screen', 'string', ['number', 'number', 'number']], ['press', null, ['string', 'number', 'number']], ['mouse', null, ['number', 'number']], ['own_keys', null, ['number']], ['front', null, []], ['state', 'number', []],
]) if (game['_trip_' + n]) trip[n] = game.cwrap('trip_' + n, r, a);
const land = makeLand(scene, await get('scenery.bin'), await get('scenery.json', 'json'), game, trip), follow = land.follow;
// ---- numbers above whoever gets hit, and arrows at the edge for a boss, a prize or a chest that is out of sight
const over = $('over'), pen = over.getContext('2d'), pops = [], popOf = new Map(), spot = new THREE.Vector3(); let numbers = true;
// With a keyboard the page shows the game's own screens and gives it every key, as on the PC. Fingers keep the big buttons of the page.
const real = !touch && !Q.has('simple') ? await new Screen(trip, game, get, over).start() : null; if (real) { document.body.classList.add('real'); trip.own_keys(1); }
function drawOver(dt, H, P, n) {
	if (real) { const soft = real.draw(dt) > .3; if (soft !== !!real.was) { real.was = soft; renderer.setPixelRatio(soft ? .22 : fine); } /* behind cards the world is soft: few pixels do that for nothing */ document.body.style.cursor = trip.state() & 1 ? '' : 'none'; }
	const k = Math.min(devicePixelRatio, 2), w = real ? over.width : over.width = innerWidth * k, h = real ? over.height : over.height = innerHeight * k, em = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--em')) * k, F = '"Arial Rounded MT Bold", "Nunito", "Trebuchet MS", system-ui, sans-serif';
	const [D, dn] = list(trip.hits, 6); if (numbers) for (let i = 0; i < dn; ++i) { const a = i * 6, id = D[a + 5], old = popOf.get(id); if (old && old.t < .3) { old.v += D[a + 3]; old.x = D[a]; old.y = D[a + 1]; old.z = D[a + 2]; old.k = Math.max(old.k, D[a + 4]); old.t = Math.min(old.t, .08); continue; } if (pops.length > (touch ? 14 : 26) && D[a + 3] < 60 + pops.length || pops.length > 60) continue; const p = { x: D[a], y: D[a + 1], z: D[a + 2], v: D[a + 3], k: D[a + 4], id, t: 0, s: (id * 37 % 11 - 5) / 5 }; pops.push(p); popOf.set(id, p); }
	const see = (x, y, z) => { spot.set(y / 100, z / 100, -x / 100).project(camera); return spot.z < 1; };
	if (real) { pen.resetTransform(); pen.letterSpacing = '0px'; if (trip.state() & 1) return; } pen.textAlign = 'center'; pen.textBaseline = 'middle'; pen.lineJoin = 'round'; pen.strokeStyle = '#0b1826';
	for (let i = pops.length; i--;) {
		const p = pops[i]; p.t += dt; if (p.t > .75) { pops.splice(i, 1); if (popOf.get(p.id) === p) popOf.delete(p.id); continue; }
		if (!see(p.x, p.y, p.z)) continue; const big = p.k === 2 ? 1.25 : Math.min(1.35, .66 + p.v / 260), pop = 1 + Math.max(0, .12 - p.t) * 5, s = em * big * pop; pen.globalAlpha = Math.min(1, (.75 - p.t) * 4); pen.font = `800 ${s}px ${F}`; pen.lineWidth = s * .22; pen.fillStyle = p.v >= 180 ? '#ff7a3c' : p.v >= 60 ? '#ffd23c' : p.k === 1 ? '#fff' : '#ffe9c9';
		const x = (spot.x * .5 + .5) * w + p.s * em * p.t * 2, y = (.5 - spot.y * .5) * h - em * 2.4 * (1 - (1 - p.t / .75) ** 2), t = Math.max(1, Math.round(p.v)); if (real && x < 410 * real.k && y > h - 190 * real.k) continue; /* the car's own signs are there */ pen.strokeText(t, x, y); pen.fillText(t, x, y);
	}
	pen.globalAlpha = 1; if (real) return; // the game has its own arrows
	for (let i = 0; i < n; ++i) {
		const a = i * 12, sort = P[a + 7]; if (sort < 3 || P[a + 9] < 8) continue; const front = see(P[a], P[a + 1], P[a + 2] + 100); if (front && Math.abs(spot.x) < .96 && Math.abs(spot.y) < .94) continue;
		let x = spot.x, y = spot.y; if (!front) { x = -x; y = -Math.abs(y) - .3; } const m = Math.max(Math.abs(x) / .9, Math.abs(y) / .8), cx = (x / m * .5 + .5) * w, cy = (.5 - y / m * .5) * h, r = em * (sort === 5 ? 1.35 : .95), turn = Math.atan2(-y * h, x * w), far = Math.hypot(P[a] - H[7], P[a + 1] - H[8]) / 100;
		pen.save(); pen.translate(cx, cy); pen.rotate(turn); pen.beginPath(); pen.moveTo(r * 1.9, 0); pen.lineTo(r * .75, -r * .75); pen.lineTo(r * .75, r * .75); pen.closePath(); pen.moveTo(r, 0); pen.arc(0, 0, r, 0, 7); pen.fillStyle = [0, 0, 0, '#ffb92b', '#46d06e', '#f54b27'][sort]; pen.lineWidth = r * .22; pen.stroke(); pen.fill(); pen.restore();
		pen.fillStyle = '#0b1826'; pen.font = `800 ${r * .95}px ${F}`; pen.fillText(sort === 5 ? '!!' : sort === 4 ? '★' : '$', cx, cy); pen.font = `800 ${em * .75}px ${F}`; pen.lineWidth = em * .18; pen.fillStyle = '#fff1d3'; pen.strokeText(`${Math.round(far)} m`, cx, cy + r * 1.75); pen.fillText(`${Math.round(far)} m`, cx, cy + r * 1.75);
	}
}
const num = game._malloc(4), list = (f, w) => { const p = f(num) >> 2, n = game.getValue(num, 'i32'); return [game.HEAPF32.subarray(p, p + n * w), n]; };
let seed = +(Q.get('seed') || 1 + Math.floor(Math.random() * 9999)), alive = false, robot = Q.has('auto'), all = Q.has('pair') ? 1 : 0, T = null, names = [];
const SETS = [['How many surfers', 0, 1, .25, 4, .25], ['How fast they run', 1, 1, .4, 3, .1], ['How fast you level up', 2, 1, .5, 4, .25], ['Seconds between crossing waves', 3, 26, 4, 60, 1], ['XP for clean landings', 4, 1, 0, 4, .25], ['How fast the big ones get tougher', 9, 1, 0, 4, .25], ['Boss health', 10, 1, .25, 4, .25], ['Seconds until the first boss', 7, 180, 20, 300, 10], ['Minutes until the win', 11, 20, 4, 30, 1], ['How hard special moves hit', 12, 1, 0, 3, .25], ['How long the ground warns you', 13, 1, .5, 2.5, .25], ['How fast endless gets harder', 14, 1, 0, 3, .25]];
function start() {
	land.clear(); names = [];
	alive = !!trip.open(seed, all); { const B = JSON.parse(trip.book()); show_car(B.car); } if (robot && trip.robot) trip.robot(1);
	for (const s of SETS) trip.set(s[1], s[6] ?? s[2]);
	$('seed').textContent = seed; if (!alive) $('wait').textContent = 'The trip could not start.';
}
// Keys by the names that Unreal has for them.
const KEYS = { ArrowLeft: 'Left', ArrowRight: 'Right', ArrowUp: 'Up', ArrowDown: 'Down', Enter: 'Enter', NumpadEnter: 'Enter', Escape: 'Escape', Space: 'SpaceBar', Tab: 'Tab', ShiftLeft: 'LeftShift', ShiftRight: 'RightShift', ControlLeft: 'LeftControl', Backspace: 'BackSpace', ...Object.fromEntries([...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'].map(c => ['Key' + c, c])), ...Object.fromEntries(['Zero', 'One', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine'].map((n, i) => ['Digit' + i, n])) };
const PAD = ['Gamepad_FaceButton_Bottom', 'Gamepad_FaceButton_Right', 'Gamepad_FaceButton_Left', 'Gamepad_FaceButton_Top', 'Gamepad_LeftShoulder', 'Gamepad_RightShoulder', 'Gamepad_LeftTrigger', 'Gamepad_RightTrigger', 'Gamepad_Special_Left', 'Gamepad_Special_Right', 'Gamepad_LeftThumbstick', 'Gamepad_RightThumbstick', 'Gamepad_DPad_Up', 'Gamepad_DPad_Down', 'Gamepad_DPad_Left', 'Gamepad_DPad_Right'], AXES = ['Gamepad_LeftX', 'Gamepad_LeftY', 'Gamepad_RightX', 'Gamepad_RightY'], TRIGGER = { 6: 'Gamepad_LeftTriggerAxis', 7: 'Gamepad_RightTriggerAxis' };
const held = new Set(), press = { ArrowLeft: 'Left', ArrowRight: 'Right', Enter: 'Enter', KeyP: 'P', Digit1: 'One', Digit2: 'Two', Digit3: 'Three', Digit4: 'Four', Escape: 'Escape', KeyR: 'R', KeyX: 'X', KeyF: 'F' };
if (Q.has('probe')) window.probe = () => JSON.stringify({ T: T.time, kmh: T.kmh, sound: sound.ctx?.state, voices: sound.voices, loops: [...sound.loops.keys()], loud: sound.peak?.(), pixels: renderer.getPixelRatio() });
let going = false; // nothing moves before the first Drive
const COIN = '<i class="coin"></i>', bank = () => { home.text = trip.keep('', 0); keep('book', home.text); };
const saveBook = () => { keep('book', trip.keep('', 0)); keep('tips', trip.told('')); };
addEventListener('visibilitychange', () => document.hidden && keep('tips', trip.told('')));
function again() { seed = 1 + Math.floor(Math.random() * 9999); start(); going = true; sound.start(); }
function drive() { trip.keep(home.text, 0); if (real) trip.front(); /* the game has its own start page */ start(); going = true; $('wait').hidden = true; document.body.classList.remove('home'); sound.start(); }
// A trip that stands still behind the title. It doesn't count as one.
function behind() { home.text = trip.keep('', 0); start(); follow(0, 0, true); trip.keep(home.text, 0); frame(.001, [0, 0, 0, 0]); }
function home(page) {
	// The title: what you drive with, what there is to reach, and Drive.
	going = false; home.page = page = page || 'drive'; const B = home.book = JSON.parse(trip.book()); show_car(B.car); document.body.classList.add('home'); $('deck').hidden = true; deck = '';
	const tick = (now, need) => need ? `<div class="bar"><i style="width:${Math.min(100, 100 * now / need).toFixed(0)}%"></i></div>` : '', num = v => v >= 100 ? Math.floor(v).toLocaleString('en') : +v.toFixed(1);
	const sale = (c, kind) => { const w = kind === 'Car' && B.shop.find(w => w.key === 'Car.' + c.name); return w ? `<button class="go two buy ${w.can ? '' : 'poor'}" data-buy="${w.key}">Or buy it: ${COIN}${w.price.toLocaleString('en')}</button>` : ''; };
	const pick = (kind, list, pre) => { const on = list.find(c => c.name === home[kind]) || list.find(c => c.on) || list[0]; return on ? `<section class="pick"><h2>${kind === 'Weapon' ? 'First weapon' : kind}</h2><div class="strip">${list.map(c => `<button class="tile ${c.on ? 'on' : ''} ${c.open ? '' : 'shut'} ${c === on ? 'seen' : ''}" data-pick="${kind}" data-name="${c.name}" title="${esc(c.title)}">${icon(pre + c.name) || (c.name === 'Buggy' ? icon('Logo') : pre ? `<em>${esc(c.title)}</em>` : '<em>The car\'s own</em>')}${c.open ? '' : '<b class="lock">🔒</b>'}</button>`).join('')}</div><p><b>${esc(on.title)}.</b> ${esc(on.open ? on.what : on.how)}${on.open ? '' : ` <small>${num(on.now)} of ${num(on.need)}</small>${tick(on.now, on.need)}${sale(on, kind)}`}</p></section>` : ''; };
	const done = B.goals.filter(g => g.done).length, near = B.goals.find(g => !g.done);
	if (real) page = 'drive';
	$('wait').className = 'home'; $('wait').hidden = false; $('wait').innerHTML = `<header>${icon('Logo').replace('<img', '<img class="logo"')}<div><h1>Survival</h1><p>The land never ends, and neither does the crowd.</p></div></header>
		<nav ${real ? 'hidden' : ''}>${[['drive', 'How to play'], ['garage', 'Garage'], ['shop', 'Shop'], ['goals', `Challenges ${done}/${B.goals.length}`]].map(([k, n]) => `<button class="tab ${k === page ? 'on' : ''}" data-page="${k}">${n}</button>`).join('')}<span class="purse">${COIN}${Math.floor(B.money).toLocaleString('en')}</span></nav>
		<main>${page === 'garage' ? pick('Car', B.cars, 'Car') + pick('Driver', B.drivers, 'Driver') + (B.weapons.length > 1 ? pick('Weapon', B.weapons, '') : '')
		: page === 'shop' ? `<p class="dim">Coins from the road pay for this. It stays for every trip, and you can always get your money back.</p><div class="wares">${B.shop.filter(w => w.kind !== 'Car').map(ware).join('')}</div>${B.shop.some(w => w.kind !== 'Car' && w.level) ? '<button class="go two" data-act="refund">Give it all back</button>' : ''}`
		: page === 'goals' ? `<div class="recs">${B.records.map(r => `<div><b>${esc(r[1])}</b>${esc(r[0])}</div>`).join('')}</div><div class="goals">${B.goals.map(goal).join('')}</div>`
		: `<div class="how"><div><b>Drive</b>${touch ? 'Hold the left side and push where you want to go. Boost, drift and your car\'s own trick are on the right.' : '<kbd>W A S D</kbd> or arrows. <kbd>Shift</kbd> boosts, <kbd>Space</kbd> drifts, <kbd>F</kbd> does the car\'s trick. A gamepad works too.'}</div><div><b>Hit them</b>Fast hits knock surfers out. Slow and stuck is how they get you. Weapons fire by themselves.</div><div><b>Grab stars and coins</b>Stars fill the bar on top, and each level you pick an upgrade. Coins buy better cars and parts for the next trip.</div><div><b>Watch the ground</b>Red shapes show where something is about to hit. Get out before they fill up.</div><div><b>Win</b>Six stretches, six bosses, about 20 minutes. After each boss two exits open: pick where the road goes. After the king you can keep going for as long as you last.</div>${near ? `<div><b>Next to reach: ${esc(near.title)}</b>${esc(near.what)}</div>` : ''}</div>`}</main>
		<footer><button class="go" data-act="drive">${real ? 'Play' : 'Drive'} <small class="nokey">Enter</small></button>${quiet()}</footer>`;
	document.querySelectorAll('.strip').forEach(e => { const x = e.querySelector('.seen'); if (x) e.scrollLeft = x.offsetLeft - e.clientWidth / 2; });
}
const ware = w => `<button class="ware ${w.can ? 'can' : ''} ${w.level >= w.most ? 'full' : ''}" data-buy="${w.key}"><i class="face">${icon('Shop' + w.key.split('.')[0]) || WARE[w.key] || '🔧'}</i><b>${esc(w.title)}</b><span>${esc(w.what)}</span><em>${'●'.repeat(w.level)}${'○'.repeat(Math.max(0, w.most - w.level))}</em><u>${w.level >= w.most ? 'Full' : `${COIN}${w.price.toLocaleString('en')}`}</u></button>`;
const goal = g => `<div class="goal ${g.done ? 'done' : ''} ${g.fresh ? 'fresh' : ''}"><b>${g.done ? '✓ ' : ''}${esc(g.title)}</b><span>${esc(g.what)}</span>${g.opens ? `<em>${esc(g.opens)}</em>` : ''}${g.done ? '' : `<div class="bar"><i style="width:${Math.min(100, 100 * g.now / g.need).toFixed(0)}%"></i></div><small>${+g.now.toFixed(1)} of ${g.need}</small>`}</div>`;
// What the boards' buttons do, and the same for keys and gamepad.
const ACT = { drive, again, shop: () => { behind(); home('shop'); }, refund: () => { if (trip.buy('')) { bank(); home('shop'); } }, home: () => { behind(); home(); }, roll: () => trip.key('R'), throw: () => trip.key('X'), take: () => trip.key('Enter'), go: () => trip.key('Enter'), on: () => trip.key('Enter'), stop: () => { if (going && !T.deck && !T.over && !T.finish && !T.paused) trip.key('Escape'); }, more: () => { $('try').hidden = !$('try').hidden; }, mute: () => { sound.loud(sound.level ? 0 : 1); keep('mute', sound.level ? '' : '1'); if (going) { deck = ''; words(); } else home(home.page); } };
const keep = (k, v) => { try { if (v === undefined) return localStorage.getItem('trip-' + k); localStorage.setItem('trip-' + k, v); } catch { return null; } };
addEventListener('keydown', e => {
	if (e.code === 'F1' || e.code === 'KeyM') { ACT.more(); e.preventDefault(); return; } if (e.code === 'KeyN') return ACT.mute();
	if (['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Tab'].includes(e.code)) e.preventDefault();
	if (e.repeat) return; held.add(e.code); if (!going) { if (['Enter', 'Space', 'NumpadEnter'].includes(e.code)) drive(); return; }
	if (real) { if (KEYS[e.code]) trip.press(KEYS[e.code], 1, 1); return; }
	if (T?.over && ['Enter', 'KeyR', 'Space'].includes(e.code) && ended > .8) return again(); if (T?.over) return;
	if ((T?.paused || T?.finish) && e.code === 'KeyR') return again();
	let k = press[e.code]; if (T?.deck) { if (e.code === 'KeyA') k = 'Left'; if (e.code === 'KeyD') k = 'Right'; if (e.code === 'Space') k = 'Enter'; }
	if (k === 'Escape' && (T?.paused || T?.finish)) k = T.paused ? 'Enter' : null;
	if (k && (T?.deck || !['R', 'X'].includes(k))) trip.key(k);
});
addEventListener('keyup', e => { held.delete(e.code); if (real && going && KEYS[e.code]) trip.press(KEYS[e.code], 0, 0); }); addEventListener('blur', () => { if (real) for (const k of held) if (KEYS[k]) trip.press(KEYS[k], 0, 0); held.clear(); if (!Q.has('film')) ACT.stop(); });
document.addEventListener('visibilitychange', () => { if (document.hidden) { sound.ctx?.suspend(); ACT.stop(); } else sound.ctx?.resume(); });
addEventListener('contextmenu', e => e.preventDefault());
if (real) {
	const at = e => { if (going) trip.mouse(e.clientX / real.scale, e.clientY / real.scale); }, NAME = ['LeftMouseButton', 'MiddleMouseButton', 'RightMouseButton'], mine = e => going && !e.target.closest?.('#try, #wait');
	addEventListener('pointermove', at); addEventListener('pointerdown', e => { if (!mine(e)) return; at(e); trip.press(NAME[e.button], 1, 1); }); addEventListener('pointerup', e => { if (going) trip.press(NAME[e.button], 0, 0); });
	addEventListener('wheel', e => { if (mine(e)) { const k = e.deltaY > 0 ? 'MouseScrollDown' : 'MouseScrollUp'; trip.press(k, 1, 1); trip.press(k, 0, 0); } });
}

// Fingers: the left half is a stick that starts where you touch. Push it where the car should go. The right half has the buttons.
const stick = { id: null, x: 0, y: 0, dx: 0, dy: 0 }, down = {};
if (touch) {
	const pad = $('pad'), knob = $('stick'), size = () => knob.offsetWidth / 2;
	pad.addEventListener('pointerdown', e => { if (e.target.closest('.key') || stick.id !== null || e.clientX > innerWidth * .6) return; stick.id = e.pointerId; stick.x = e.clientX; stick.y = e.clientY; pad.setPointerCapture(e.pointerId); Object.assign(knob.style, { left: stick.x + 'px', top: stick.y + 'px', bottom: 'auto', opacity: 1 }); });
	pad.addEventListener('pointermove', e => { if (e.pointerId !== stick.id) return; let x = (e.clientX - stick.x) / size(), y = (e.clientY - stick.y) / size(); const l = Math.max(1, Math.hypot(x, y)); stick.dx = x / l; stick.dy = y / l; knob.firstElementChild.style.transform = `translate(${stick.dx * size()}px, ${stick.dy * size()}px)`; });
	const up = e => { if (e.pointerId !== stick.id) return; stick.id = null; stick.dx = stick.dy = 0; knob.style.opacity = .75; knob.firstElementChild.style.transform = ''; }; pad.addEventListener('pointerup', up); pad.addEventListener('pointercancel', up);
	for (const [id, k] of [['kBoost', 'boost'], ['kDrift', 'drift']]) { const b = $(id), off = () => { down[k] = false; b.classList.remove('down'); }; b.addEventListener('pointerdown', e => { down[k] = true; b.classList.add('down'); b.setPointerCapture(e.pointerId); e.preventDefault(); }); b.addEventListener('pointerup', off); b.addEventListener('pointercancel', off); }
	$('kTrick').addEventListener('pointerdown', () => trip.key('F')); $('kStop').addEventListener('click', ACT.stop);
}
const pads = [];
function input() {
	const on = (...k) => k.some(x => held.has(x)); let gas = on('KeyW', 'ArrowUp') - on('KeyS', 'ArrowDown'), steer = on('KeyD', 'ArrowRight') - on('KeyA', 'ArrowLeft'), boost = on('ShiftLeft', 'ShiftRight') || down.boost, drift = on('Space') || down.drift;
	if (stick.id !== null) {
		const far = Math.hypot(stick.dx, stick.dy), to = Math.atan2(stick.dx, -stick.dy); // 0 is straight on
		if (far > .15) { if (Math.abs(to) > 2.5) { gas = -far; steer = -stick.dx; } else { gas = Math.min(1, far * 1.25); steer = Math.max(-1, Math.min(1, to / .9)); } }
	}
	const pad = [...(navigator.getGamepads?.() || [])].find(p => p?.connected);
	if (pad && real && going) {
		pad.buttons.forEach((b, i) => { if (TRIGGER[i] && Math.abs(b.value - (pads['t' + i] || 0)) > .01) trip.press(TRIGGER[i], 1, pads['t' + i] = b.value); const d = b.value > .5; if (PAD[i] && d !== !!pads[i]) { pads[i] = d; trip.press(PAD[i], +d, +d); } });
		AXES.forEach((n, i) => { const v = (i % 2 ? -1 : 1) * (Math.abs(pad.axes[i]) > .12 ? pad.axes[i] : 0); if (Math.abs(v - (pads[n] || 0)) > .01 || !v && pads[n]) trip.press(n, 1, pads[n] = v); }); return [0, 0, 0, 0];
	}
	if (pad) {
		const b = i => pad.buttons[i]?.value || 0, x = Math.abs(pad.axes[0]) > .12 ? pad.axes[0] : 0; if (!gas) gas = b(7) - b(6); if (!steer) steer = x; boost ||= b(0) > .5; drift ||= b(1) > .5;
		for (const [i, k] of [[0, 'Enter'], [14, 'Left'], [15, 'Right'], [2, 'P'], [3, 'R'], [4, 'F'], [9, 'Escape']]) {
			const d = b(i) > .5, was = pads[i]; pads[i] = d; if (!d || was) continue; if (!going) { if (i === 0 || i === 9) drive(); continue; }
			if (T?.over) { if (i === 0 && ended > .8) again(); } else if (i === 3 && (T?.paused || T?.finish)) again(); else if (i !== 0 && i !== 3 || T?.deck || T?.paused || T?.finish) trip.key(k === 'Escape' && T?.paused ? 'Enter' : k);
		}
	}
	return [gas, steer, +boost, +drift];
}

const O = new THREE.Object3D(), C = new THREE.Color(), sound = new Sound(trip, game, get);
O.rotation.order = 'YXZ';
function show(dt) {
	const h = trip.head() >> 2, H = game.HEAPF32.slice(h, h + 28); if (T.moves !== show.moves) { if (show.moves !== undefined) land.clear(); show.moves = T.moves; } /* another land lies there now */ follow(H[7], H[8], Q.has('film') || !land.tiles.size);
	place(camera, H, 0); turn(camera, H, 3); camera.fov = 2 * Math.atan(Math.tan(H[14] * Math.PI / 360) * 9 / 16) * 180 / Math.PI; camera.updateProjectionMatrix();
	place(car, H, 7); turn(car, H, 10); car.scale.setScalar(H[15] || 1); for (const w of wheels) { const a = 16 + w.userData.i * 3; w.position.y = w.userData.y + H[a] / 100; w.rotation.y = -H[a + 1] * Math.PI / 180; w.rotation.x = (w.rotation.x + H[a + 2] * dt) % (2 * Math.PI); }
	sun.position.copy(car.position).add(new THREE.Vector3(-38, 70, 30)); sun.target.position.copy(car.position);
	const A = AIR[T?.zone || 0] || AIR[0], k = 1 - Math.exp(-dt * 1.2); scene.background.lerp(A[0], k); scene.fog.color.copy(scene.background); sky.color.lerp(A[1], k); sky.groundColor.lerp(A[2], k); sun.color.lerp(A[3], k); sun.intensity += (A[4] - sun.intensity) * k;
	// what floats above those you should notice
	const [P, n] = list(trip.people, 12); let m = 0; drawOver(dt, H, P, n); land.mark(...list(trip.dangers, 11), H[7], H[8]);
	for (let i = 0; i < n && m < 60; ++i) {
		const a = i * 12, size = P[a + 6] / 1.8, sort = P[a + 7]; if (sort < 2 || sort === 5 || P[a + 9] < 8) continue;
		place(O, P, a); O.position.y += 2.6 * size + .3 * Math.sin(T.time * 5); O.rotation.set(0, T.time * 3, 0); O.scale.setScalar(1); O.updateMatrix(); marks.setMatrixAt(m, O.matrix); marks.setColorAt(m++, C.set([0, 0, 0xff5a36, 0xffc928, 0x46e07a][sort]));
	}
	marks.count = m; marks.instanceMatrix.needsUpdate = true; if (marks.instanceColor) marks.instanceColor.needsUpdate = true;
	// stars, chests, water, rings, dust
	const [B, bn] = list(trip.bits, 8), sets = [stars, chests, chests, drops, rings, puffs, coins, balls], c = new Map(sets.map(s => [s, 0]));
	for (let i = 0; i < bn; ++i) {
		const a = i * 8, kind = B[a], s = sets[kind], at = c.get(s); if (at >= s.instanceMatrix.count) continue; c.set(s, at + 1);
		place(O, B, a + 1); O.rotation.set(0, kind < 3 ? T.time * (kind ? 0 : 3) + i : kind === 6 ? T.time * 4 + B[a + 1] * .003 : 0, 0); if (kind === 7) O.rotation.set(T.time * 5 + i, i, 0); O.scale.setScalar(B[a + 4] / 100); if (kind === 5) O.quaternion.copy(camera.quaternion); if (kind === 0) { O.scale.multiplyScalar(.6); O.position.y += .5; } if (kind === 4) O.position.y += .4; if (kind === 6) O.position.y += .55; if (kind === 1 || kind === 2) O.position.y += .5; O.updateMatrix(); s.setMatrixAt(at, O.matrix);
		if (kind && kind < 6) s.setColorAt(at, kind === 2 ? C.set(0xffc928) : kind === 1 ? C.set(0xb5642c) : C.setRGB(B[a + 5], B[a + 6], B[a + 7]));
	}
	for (const [s, v] of c) { s.count = v; s.instanceMatrix.needsUpdate = true; if (s.instanceColor) s.instanceColor.needsUpdate = true; }
	// whatever the game draws itself
	const [G, gn] = list(trip.things, 18), t = { Sphere: 0, Cylinder: 0, Plane: 0 }; while (names.length < trip.names()) names.push(dressed(trip.name(names.length))); actors.begin(camera.position); land.prop.begin();
	for (let i = 0; i < gn; ++i) {
		const a = i * 18, name = names[G[a]], plain = PLAIN[name], known = !plain && actors.has(name); if (!plain && !known && land.prop.has(name)) { place(O, G, a + 1); turn(O, G, a + 4); O.scale.set(G[a + 9], G[a + 10], G[a + 8]); land.prop.add(name, O); continue; } if (!plain && !known) { if (!missing.has(name)) missing.add(name); continue; } if (plain && t[name] >= plain.instanceMatrix.count) continue;
		place(O, G, a + 1); turn(O, G, a + 4); O.scale.set(G[a + 9], G[a + 10], G[a + 8]); if (known) { actors.add(name, O, G, a + 11); continue; }
		const n = t[name]++, bright = name === 'Cylinder' ? 1 + Math.min(1, G[a + 15] * .12) : 1, clear = G[a + 14] > 0; if (name === 'Sphere') { O.quaternion.copy(camera.quaternion); O.scale.setScalar(Math.max(O.scale.x, O.scale.z)); O.position.lerp(camera.position, Math.min(.5, .6 * O.scale.x / Math.max(1, O.position.distanceTo(camera.position)))); }
		O.updateMatrix(); plain.setMatrixAt(n, O.matrix); if (clear) C.setRGB(Math.min(1, G[a + 11] * bright), Math.min(1, G[a + 12] * bright), Math.min(1, G[a + 13] * bright)); else C.set(name === 'Plane' ? 0x221a30 : 0xfff3dc); plain.setColorAt(n, C); plain.solid.setX(n, clear ? G[a + 14] * (name === 'Sphere' ? .7 : 1) : name === 'Plane' ? .16 : .6);
	}
	for (const n in PLAIN) { const p = PLAIN[n]; p.count = t[n]; p.instanceMatrix.needsUpdate = p.instanceColor.needsUpdate = p.solid.needsUpdate = true; } actors.end(); land.prop.end();
	if (sound.ctx) { const r = new THREE.Vector3(1, 0, 0).applyQuaternion(camera.quaternion); sound.frame(trip.sounds(), [H[0], H[1], H[2]], [-r.z, r.x, r.y]); }
	renderer.render(scene, camera);
}

/** The clothes of a land aren't on the page, so its people wear the beach's. */
function dressed(n) { const m = /^(.+?)(Ski|Ship|Airport|Moon|Dam|Corn|Redwater|Desert|Canyon)_(\d)$/.exec(n); return m && !actors.has(n) ? [`${m[1]}_${m[3]}`, `Kip_${m[3]}`].find(x => actors.has(x)) || n : n; }
const two = s => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(Math.floor(s % 60)).padStart(2, '0')}`, esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]); let deck = '', kit = '', ended = 0, trail = 1, best = null;
const icon = n => icons[n] ? `<img src="${icons[n]}" alt="">` : '', put = (id, v) => { const e = $(id); if (e.textContent !== v) e.textContent = v; }, wide = (id, v) => { $(id).style.width = Math.max(0, Math.min(100, 100 * v)).toFixed(1) + '%'; };
const power = () => { const d = (T.dealt || []).slice(0, 6), all = (T.dealt || []).reduce((s, x) => s + x[2], 0); return d.length ? `<div id="dealt">${d.map(x => `<span>${icon(x[0])}</span><span>${esc(x[1])}</span><div class="bar"><i style="width:${(100 * x[2] / d[0][2]).toFixed(0)}%"></i></div><b>${Math.round(100 * x[2] / all)}%</b>`).join('')}</div>` : ''; };
const chips = () => (T.has || []).map(h => `<div class="chip k${h[3]}" title="${esc(h[1])}">${icon(h[0]) || `<i>${FACE[h[0]] || esc(h[1].slice(0, 2))}</i>`}${h[3] === 4 ? '' : `<b>${h[2]}</b>`}</div>`).join('');
const sums = () => `<div class="sum">${[[two(T.time), 'time', T.time > (best?.time || 0)], [T.kills.toLocaleString('en'), 'knocked out', T.kills > (best?.kills || 0)], [T.level, 'level', T.level > (best?.level || 0)], [T.bosses, T.bosses === 1 ? 'boss' : 'bosses', T.bosses > (best?.bosses || 0)]].map(([v, n, b]) => `<div><b class="${b && best ? 'new' : ''}">${v}</b>${n}${b && best ? ', a record' : ''}</div>`).join('')}</div>`;
const earned = () => `<p class="cash">${COIN} +${Math.floor(T.money).toLocaleString('en')} gas money <small>${Math.floor(T.purse).toLocaleString('en')} to spend in the shop</small></p>`;
const quiet = () => `<button class="go two" data-act="mute">${sound.level ? 'Sound on' : 'Sound off'}</button>`;
/** The boards: picking a card, the pause, the finish and the end. */
function words() {
	const touchy = touch || !matchMedia('(any-hover: hover)').matches;
	const KIND = ['--red', '--teal', '--gold', '--blue', '--violet', '--navy', '--violet', '--navy'], RARE = ['', 'rare', 'epic'];
	const d = T.deck ? `<h1>${esc(T.cards)}</h1><div class="row">${T.deck.map((c, i) => `<button data-i="${i}" class="card ${RARE[c[5]]} ${i === T.picked && !T.all ? 'on' : ''}">${icon(c[3]) || `<div class="face">${FACE[c[3]] || '✨'}</div>`}<em class="tag" style="--t:var(${c[7] ? '--violet' : KIND[c[6]]})">${esc(c[2] || 'Right now')}</em><b>${esc(c[0])}</b><span>${esc(c[1])}</span>${c[4] ? `<small>${esc(c[4])}</small>` : ''}${c[8] ? '<small>Kept from last time</small>' : ''}${T.all ? '' : `<kbd>${i + 1}</kbd>`}</button>`).join('')}</div>${T.all ? '<button class="go" data-act="take">Take it all <small class="nokey">Enter</small></button>' : `<div class="row">${T.canRoll ? `<button class="go two" data-act="roll">New cards (${T.rolls}) <small class="nokey">R</small></button>` : ''}${T.deck[T.picked]?.[9] ? `<button class="go two" data-act="throw">Never show this one again (${T.throws}) <small class="nokey">X</small></button>` : ''}</div>${T.about === 1 ? '<p class="dim nokey"><kbd>P</kbd> keeps a card for next time.</p>' : ''}`}`
		: T.over ? `<h1 class="${T.won ? 'won' : 'red'}">${T.won ? `You won, then lasted ${two(T.late)} more!` : 'Wiped out!'}</h1>${sums()}${earned()}${power()}<div id="kit">${chips()}</div>${(T.fresh || []).length ? `<div class="goals">${T.fresh.map(goal).join('')}</div>` : T.closest ? `<p class="dim">So close</p><div class="goals">${goal(T.closest)}</div>` : ''}<div class="row"><button class="go" data-act="again">Drive again <small class="nokey">Enter</small></button><button class="go two" data-act="shop">Shop</button><button class="go two" data-act="home">Garage and challenges</button></div>` : T.finish ? `<h1 class="won">You won!</h1><p>All ${T.bosses} bosses are beaten and the whole trip is yours. Keep driving if you like: every minute brings one more danger, so see how long you last.</p>${sums()}${power()}<div id="kit">${chips()}</div>${earned()}<div class="row"><button class="go" data-act="go">Keep driving <small class="nokey">Enter</small></button><button class="go two" data-act="home">Stop here</button></div>`
		: T.paused ? `<h1>Pit stop</h1><p>${esc(T.land)} · ${two(T.time)} · ${T.kills} knocked out</p><div id="kit">${chips()}</div><button class="go" data-act="on">Keep driving <small class="nokey">Esc</small></button><div class="row"><button class="go two" data-act="again">New trip <small class="nokey">R</small></button><button class="go two" data-act="home">Garage</button>${quiet()}<button class="go two" data-act="more">Things to try <small class="nokey">M</small></button></div>` : '';
	if (d !== deck) { const same = deck && d && T.deck && $('deck').querySelectorAll('.card').length === T.deck.length && deck.replaceAll(' on"', ' "') === d.replaceAll(' on"', ' "'); deck = d; if (same) $('deck').querySelectorAll('.card').forEach((c, i) => c.classList.toggle('on', i === T.picked)); else { $('deck').innerHTML = d; $('deck').hidden = !d; } }
}
/** The car's own trick, and how far along a stunt is that you do bit by bit. */
function trick() {
	const b = $('kTrick'), ready = T.trickReady >= .999; b.hidden = !T.trick; if (T.trick) { put('trickName', T.trick); b.style.setProperty('--full', `${(T.trickReady * 100).toFixed(0)}%`); b.classList.toggle('ready', ready || !!T.tricking); }
	const r = $('ready'); r.hidden = !T.trick; if (T.trick) { put('readyName', `${T.trick}${T.tricking ? '!' : ready ? '' : ` ${Math.floor(T.trickReady * 100)}%`}`); r.classList.toggle('on', ready || !!T.tricking); }
	const now = [T.circle > .12 && ['Doughnut', T.circle], T.snow > .05 && ['Snowball', T.snow], T.shaves > .05 && ['Close shaves', T.shaves]].filter(Boolean).filter(x => x[1] < 1).slice(0, 1)[0], e = $('stunt'); e.hidden = !now; if (now) { put('stuntName', now[0]); wide('stuntBar', now[1]); }
}
function hud(dt) {
	if (T.finish && !hud.won) { hud.won = true; saveBook(); } if (!T.won) hud.won = false;
	if (!T.over) { ended = 0; if (!best) best = JSON.parse(keep('best') || '{}'); } else { if (!ended) setTimeout(() => { saveBook(); const b = best || {}; keep('best', JSON.stringify(Object.fromEntries(['time', 'kills', 'level', 'bosses'].map(k => [k, Math.max(b[k] || 0, T.over ? T[k] : 0)])))); }, 0); ended += dt; }
	put('level', `Level ${T.level}`); wide('xp', T.xp / T.need); put('clock', two(T.time)); put('kills', `${T.kills.toLocaleString('en')} KOs`); put('kmh', `${Math.round(T.kmh)} km/h`); put('goal', T.won ? `You won! Endless +${two(T.late)}` : T.bossIn !== undefined ? `Boss ${T.bosses + 1} of ${T.goal} in ${two(T.bossIn)}` : `Boss ${T.bosses + (T.boss ? 1 : 0)} of ${T.goal}`); put('money', Math.floor(T.money).toLocaleString('en')); trick(); $('land').innerHTML = `${esc(T.land)}<small>${esc(T.next)}</small>`;
	wide('health', T.health); $('health').style.setProperty('--c', T.health < .35 ? '#ff4b3a' : '#5fdb6e'); wide('boost', T.boost); { const w = T.say && !/^Clean landing.*\+[1-4] XP/.test(T.say) ? T.say : ''; $('say').classList.toggle('on', !!w); if (w && $('say').dataset.w !== w) { $('say').dataset.w = w; $('say').innerHTML = w.split(/ +\/ +/).map((x, i) => i ? `<small>${esc(x)}</small>` : esc(x)).join(''); } }
	const c = T.chain ? `${T.chain} ×<small>land clean to bank it</small>` : ''; if ($('chain').dataset.c !== c) { $('chain').dataset.c = c; $('chain').innerHTML = c; } const k = chips(); if (k !== kit) $('has').innerHTML = kit = k;
	const S = $('stop'); S.hidden = !T.stop || !!T.boss; if (T.stop) { S.firstElementChild.style.transform = `rotate(${T.stopTurn}deg)`; const w = T.stopHeld > 0 ? `Hold on at ${T.stop}!` : `${T.stop} · ${Math.round(T.stopMetres / 10) * 10} m`; if (S.children[1].textContent !== w) S.children[1].textContent = w; S.children[2].hidden = !(T.stopHeld > 0); wide('held', T.stopHeld); }
	{ // a hit: the side it came from, how much it took, and the red edge of the screen
		const hits = (T.hits || []).filter(h => !T.over), e = $('from'), L = T.hitShows ?? 1, lost = hits.reduce((s, h) => s + h[1], 0), fresh = hits.length ? 1 - Math.min(...hits.map(h => h[0])) / .9 : 0; while (e.children.length < hits.length) e.append(document.createElement('i'));
		for (let i = 0; i < e.children.length; ++i) { const h = hits[i], x = e.children[i]; x.style.opacity = h && h[2] < 900 ? Math.min(1, (1 - h[0] / .9) * 1.6) * Math.min(1, L) : 0; if (h) { x.style.transform = `rotate(${h[2]}deg)`; x.style.borderTopWidth = `${(.5 + Math.min(.15, h[1]) * 9) * L}em`; } }
		$('hurt').style.opacity = Math.max(L && lost ? Math.min(.85, .25 + lost * 5) * fresh * Math.min(1, L) : 0, T.health < .25 && !T.over ? .22 + .12 * Math.sin(T.time * 6) : 0); const m = $('minus'); m.style.opacity = lost && L ? Math.min(1, fresh * 2) : 0; if (lost) put('minus', `-${Math.max(1, Math.round(lost * T.healthMax))}`);
		trail = Math.max(T.health, trail - dt * (fresh > .3 ? 0 : .5)); wide('trail', trail);
	}
	$('keys').style.opacity = T.time < 14 ? .85 : 0;
	$('boss').hidden = !T.boss; $('say').classList.toggle('low', !!T.boss); if (T.boss) { put('bossName', T.boss); wide('bossBar', T.bossHealth); } if (!real) words();
}
$('deck').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.dataset.act) { b.blur(); ACT[b.dataset.act](); } else trip.key(['One', 'Two', 'Three', 'Four'][b.dataset.i]); });
$('wait').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; b.blur(); sound.start(); if (b.dataset.act) return ACT[b.dataset.act](); if (b.dataset.page) return home(b.dataset.page); if (b.dataset.buy) { const main = () => document.querySelector('.home main'), y = main().scrollTop; trip.keep(home.text, 0); if (trip.buy(b.dataset.buy)) { bank(); sound.play?.('Trick'); home(home.page); main().scrollTop = y; } else { b.classList.remove('no'); void b.offsetWidth; b.classList.add('no'); } return; } const { pick: kind, name } = b.dataset; if (!kind) return; home[kind] = name; trip.keep(home.text, 0); if (trip.pick(kind, name)) saveBook(); home.text = trip.keep('', 0); const all = () => [...document.querySelectorAll('.strip, .home main')], at = all().map(x => [x.scrollLeft, x.scrollTop]); home('garage'); all().forEach((x, i) => { [x.scrollLeft, x.scrollTop] = at[i]; }); });
// Pictures for the cards that have none of their own yet.
const WARE = { Bumper: '🛡️', SparkPlugs: '⚡', FuelPump: '⛽', Nozzle: '🚿', BullBar: '🐂', StuntSchool: '🤸', Engine: '🏎️', Magnet: '🧲', Guidebook: '🗺️', Horseshoe: '🍀', PiggyBank: '🐷', Toolbox: '🧰', SpareCards: '🃏', Bin: '🗑️', HeadStart: '🎒', Breakdown: '🛟' };
const FACE = { SidewaysSplash: '🌊', BatteringRam: '🐏', CloseShave: '🪒', FlipBombs: '🎈', Doughnut: '🍩', Slipstream: '💨', Snowball: '⛄', BunnyHop: '🐇', Backfire: '🔥', AirFreshener: '🌲', SpareTire: '🛞', FuzzyDice: '🎲', Bobblehead: '🐶', RacingStripes: '🏁', BumperSticker: '🏷️', CupHolder: '🥤', RoofRack: '🧳', Sunroof: '☀️', JerryCan: '⛽', DuctTape: '🩹', FishingMagnet: '🧲', CoolBox: '🧊', LuckyPenny: '🍀', HotSauce: '🌶️', WhoopeeCushion: '🎉', SnowGlobe: '🔮', VacuumCleaner: '🧹', SpeedTicket: '👮', SpareKey: '🔑', GardenGnome: '🧙', CrackedWindshield: '💥', SecondSpare: '🛟', Trophy: '🏆', NoSpeedLimit: '🚀', LowGravity: '🌙', WideLoad: '🚛', RoadWorks: '🚧', ExpressLane: '⚡', WildAnimals: '🦘', FreeParking: '🅿️', Passengers: '👨‍👩‍👧', SlipperyRoad: '🍌', DeadEnd: '💀', TollRoad: '💰', ScenicRoute: '🗺️', TuneDamage: '🔩', TuneRate: '🛢️', TuneHealth: '🛡️', TuneArea: '🚿', Keep: '↔️' };
$('try').innerHTML = '<h2>Things to try</h2>' + SETS.map((s, i) => `<label>${s[0]} <output>${s[2]}</output><input type="range" data-i="${i}" min="${s[3]}" max="${s[4]}" step="${s[5]}" value="${s[2]}"></label>`).join('') + '<div class="acts"><button data-do="0">Next level</button><button data-do="1">Crossing wave</button><button data-do="2">Prize</button><button data-do="3">Boss</button><button data-do="6">Elite</button><button data-do="7">Surprise</button><button data-do="9">Win now</button><button data-do="5">Endless now</button><button data-do="8,1000">1,000 gas money</button><button data-do="4,0">To the beach</button><button data-do="4,1">To the moon</button><button data-all>Only beach and moon</button><button data-numbers>Damage numbers: on</button><button data-open>Unlock everything</button><button data-forget>Forget my progress</button><button data-reset>Reset</button></div><small>Trip <b id="seed"></b></small>';
$('try').addEventListener('input', e => { const s = SETS[e.target.dataset.i]; s[6] = +e.target.value; e.target.previousElementSibling.textContent = s[6]; trip.set(s[1], s[6]); });
$('try').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; b.blur(); if (b.dataset.do) { const [a, w] = b.dataset.do.split(',').map(Number); trip.do(a, w || 0); if (a === 8 && !going) { bank(); home(home.page); } } else if ('open' in b.dataset || 'forget' in b.dataset) { trip.keep('', 'open' in b.dataset ? 2 : 1); saveBook(); home.text = trip.keep('', 0); if (!going) home(home.page); } else if ('numbers' in b.dataset) { numbers = !numbers; pops.length = 0; keep('numbers', numbers ? 'on' : '1'); b.textContent = `Damage numbers: ${numbers ? 'on' : 'off'}`; } else if ('all' in b.dataset) { all = all ? 0 : 1; b.textContent = all ? 'All eight lands' : 'Only beach and moon'; again(); } else { for (const s of SETS) { s[6] = s[2]; trip.set(s[1], s[2]); } document.querySelectorAll('#try input').forEach(i => { i.value = SETS[i.dataset.i][2]; i.previousElementSibling.textContent = i.value; }); } });

if (keep('mute')) sound.level = 0; if (real ? keep('numbers') !== 'on' : keep('numbers') === '1') /* the game has no numbers over heads, so they are only a thing to try */ document.querySelector('[data-numbers]').click();
trip.told(keep('tips') || ''); trip.keep(keep('book') || '', 0); home.text = trip.keep('', 0);
start(); if (!Q.has('film')) trip.keep(home.text, 0); follow(0, 0, true); T = JSON.parse(trip.text()); $('wait').hidden = true; await actors.ready();
function frame(dt, inp) { if (!alive) return false; alive = !!trip.step(dt, ...inp); if (!alive) { if (real) { saveBook(); const to = trip.state(); document.body.style.cursor = ''; real.was = false; renderer.setPixelRatio(fine); if (to & 4) again(); else { behind(); home(); } } return false; } T = JSON.parse(trip.text()); hud(dt); show(dt); return true; }
if (Q.has('film')) { going = true; window.film = { scene, car, THREE, show_car, step: (dt, inp) => frame(dt, inp || [0, 0, 0, 0]), text: () => T, trip, missing, actors, renderer, counts: () => [...actors.pools].filter(p => p[1].used).map(([n, p]) => n + ':' + p.used).join(' ') + ' missing ' + [...missing].join(' ') }; }
else {
	// Nothing moves until the first key or tap: a page inside another one gets no keys before that, and no sound either.
	going = robot; if (!going) { behind(); home(); }
	const turntable = dt => { // the car turns slowly behind the title
		turntable.a = (turntable.a || .6) + dt * .35; const p = car.position, wide = innerWidth > innerHeight * 1.2; camera.position.set(p.x + Math.sin(turntable.a) * 8.6, p.y + 2.8, p.z + Math.cos(turntable.a) * 8.6); camera.lookAt(p.x, p.y + .6, p.z); camera.setViewOffset(innerWidth, innerHeight, wide ? -innerWidth * .27 : 0, wide ? 0 : -innerHeight * .2, innerWidth, innerHeight); renderer.render(scene, camera); camera.clearViewOffset(); };
	let last = 0, slow = 0, coarser = false; requestAnimationFrame(function loop(t) {
		const real = (t - last) / 1000 || .016, dt = Math.min(.05, real); last = t; requestAnimationFrame(loop); if (coarser) { coarser = false; renderer.setPixelRatio(fine); } const inp = input();
		try { if (going) frame(dt, inp); else turntable(dt); loop.bad = 0; } // one bad picture mustn't stop the trip
		catch (e) { console.error(e); if (++loop.bad === 30) { const d = document.createElement('div'); d.style.cssText = 'position:fixed;left:1em;bottom:1em;z-index:99;background:#14253c;color:#fff;padding:.6em .9em;border-radius:.4em;font:16px sans-serif'; d.textContent = 'The game got stuck: ' + String(e.message || e).slice(0, 160) + '. Reload the page to drive on.'; document.body.append(d); } }
		// Fewer pixels when the device can't keep up, step by step, and quickly when it is far off.
		if (going && !document.hidden && !real?.was) { slow = Math.max(-60, slow + (real > .045 ? 3 : real > .021 ? 1 : -1)); if (slow > 45 && fine > .7) { fine *= .84; coarser = true; if (fine < .9) actors.rough = 2.4; slow = 0; } }
	});
}
