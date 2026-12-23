// Surfers who leave the road. game.mjs, more-towers.mjs and players.mjs call these when a round has o.roam.
// Everybody still starts at one of the four landing places. Whoever roams leaves the road somewhere, heads for one of 16 gates in a ring around the tank and goes in from there.
import { DT } from './game.mjs'; import { fieldsFor, GATES } from './fields.mjs';
const FAR = 65535, TAU = 2*Math.PI, D2 = (a, b) => (a.x-b.x)**2 + (a.y-b.y)**2, dist = (a, b) => Math.sqrt(D2(a, b)), dir = {x: 0, y: 0};
export const ROAM = {
  share: 0.75,        // how many normal surfers leave the road
  ramp: [0.35, 0.45, 0.55, 0.65], // the first waves are calmer: this much of that share. After that all of it
  type: {SmallSurfer: 1, TowerBreaker: 1, CrowdCarrier: 0, ChainSurfer: 0}, // fixed shares. Bosses stay on the road, geese and kites have their own ways
  leaveFrom: 0.03, leaveTo: 0.5, // where along the road they leave it
  spread: 180,        // how far around the tank they go, in degrees to each side of where they come from
  detour: 1.7,        // but never more than this many times the direct way, plus 40 m
  ring: 80,           // m from the tank to the gates
  pack: 8,            // friends who stay together, at most one group from the wave plan
  wander: 0,          // chance to change their mind at the gate and go on to another one. Off: everybody means the tank
  sway: 0.5,          // how much they weave, in radians
  aggro: {TowerBreaker: 18, BoardGiant: 22, SharkRider: 20, SurferKing: 22}, // m. Only these turn on a tower, and only this close. Always less than any tower can reach
  touch: false,       // off, because attacks.mjs does this for everybody, with and without roads
  flatten: 12,        // a car at least this fast (m/s) flattens small surfers with one hit. 0 = off
  kites: 90,          // degrees around the tank for kites
  crowdR: 26,         // "a whole road" becomes everyone this close to the biggest crowd
};
export function setup(g) { if (!g.o.roam) return; const r = g.o.roam === true ? {} : g.o.roam; g.roam = {...ROAM, ...r, type: {...ROAM.type, ...r.type}, aggro: {...ROAM.aggro, ...r.aggro}}; newWave(g); }
export function newWave(g) { if (g.roam) { g.field = fieldsFor(g.o.map ?? 'Coast', g.map, Math.min(15, g.wave), g.roam.ring); if (g.roam.moreSites) g.sitesNow ??= moreSites(g); } }
// Trial: extra tower squares. {n: 8, at: 50} is a ring around the tank, {every: 16} is a square everywhere it's flat enough
const extra = new Map();
function moreSites(g) {
  const m = g.roam.moreSites, key = g.map.info.Name + JSON.stringify(m); if (extra.has(key)) return extra.get(key); const f = g.field, t = g.map.tank, out = [...g.map.sites], spots = [];
  if (m.n) for (let k = 0; k < m.n; k++) for (const [da, dr] of [[0, 0], [.1, 0], [-.1, 0], [0, 6], [0, -6], [.2, 5], [-.2, 5], [.2, -5], [-.2, -5], [0, 12], [.25, 10], [-.25, 10]]) { const a = (k + 0.5)/m.n*TAU + da, p = {x: t.x + Math.cos(a)*(m.at + dr), y: t.y + Math.sin(a)*(m.at + dr)}; if (fits(p)) { add(p); break; } }
  else for (let x = -300; x <= 300; x += m.every) for (let y = -300; y <= 300; y += m.every) { const p = {x: t.x + x, y: t.y + y}; if (dist(p, t) > 30 && fits(p)) add(p); }
  function fits(p) { const i = f.at(p.x, p.y); return i >= 0 && f.tank[i] < FAR && Math.abs((f.z[i+2] ?? 0) - f.z[i-2]) < 1.6 && Math.abs((f.z[i+2*f.w] ?? 0) - f.z[i-2*f.w]) < 1.6 && out.every(o => dist(o, p) > 11) && g.map.roads.every(r => r.px.every((x, k) => k % 2 || (x-p.x)**2 + (r.py[k]-p.y)**2 > 49)); }
  function add(p) { out.push({id: 100 + out.length, x: p.x, y: p.y, group: 0, from: 1, near: g.map.roads.map(r => { let best = 1e9, at = 0; for (let i = 0; i <= r.len; i++) { const q = (r.px[i]-p.x)**2 + (r.py[i]-p.y)**2; if (q < best) { best = q; at = i; } } return {d: Math.sqrt(best), s: at}; })}); }
  extra.set(key, out); return out;
}
const sideOf = (g, p) => Math.atan2(p.y - g.map.tank.y, p.x - g.map.tank.x);
function pickGate(g, i, a0, spread) {
  const f = g.field, r = g.roam, direct = f.tank[i]; for (let k = 0; k < 8; k++) { const a = a0 + (g.rand() + g.rand() - 1)*spread/180*Math.PI, n = ((Math.floor(a/TAU*GATES) % GATES) + GATES) % GATES, way = f.gates[n].far[i]; if (way < FAR && way + f.tank[f.gates[n].i] <= direct*r.detour + 400) return n; } return -1;
}
// What a newcomer will do. One pack makes one plan.
export function plan(g, e, pack) {
  const r = g.roam; if (!r) return; e.sway = pack.sway ??= g.rand()*TAU; e.free = false; e.gate = -1; e.tried = null;
  if (e.fly) { if (e.boss || !r.kites) return; const t = g.map.tank, road = g.map.roads[e.road], a = pack.air ??= Math.atan2(road.py[0]-t.y, road.px[0]-t.x) + (g.rand() + g.rand() - 1)*r.kites/180*Math.PI; e.way = {x: t.x + Math.cos(a)*r.ring*1.2 + (g.rand()-0.5)*10, y: t.y + Math.sin(a)*r.ring*1.2 + (g.rand()-0.5)*10}; return; }
  if (e.boss || e.b.FirstTarget === 'Car') { e.leaveAt = Infinity; return; }
  const share = r.type[e.type] ?? r.share*(r.ramp[g.wave-1] ?? 1); e.leaveAt = g.rand() < share ? g.map.roads[e.road].len*(pack.leave ??= r.leaveFrom + (r.leaveTo - r.leaveFrom)*g.rand()) + g.rand()*4 : Infinity; e.pack = pack;
}
export function goFree(g, e) { const i = g.field.at(e.x, e.y); if (i < 0 || g.field.tank[i] === FAR) { e.leaveAt += 6; return; } e.free = true; e.offRoad = false; e.guard = null; const p = e.pack ?? {}; e.gate = p.gate ??= pickGate(g, i, sideOf(g, e), g.roam.spread); }
// Metres still to walk, for everyone
export function left(g, e) {
  if (e.fly) return dist(e, g.map.tank) + (e.way && !e.boss ? 40 : 0); if (!e.free) return g.map.roads[e.road].len - e.s;
  const f = g.field, i = f.at(e.x, e.y), G = e.gate >= 0 ? f.gates[e.gate] : null; if (i < 0) return 300; const d = G && G.far[i] < FAR ? G.far[i] + f.tank[G.i] : f.tank[i]; return d === FAR ? Math.max(20, dist(e, g.map.tank)) : d/10;
}
function step(g, e, dx, dy, m) { const f = g.field, i = f.at(e.x, e.y); while (m > 0) { const q = Math.min(m, 1.5), x = e.x + dx*q, y = e.y + dy*q, j = f.at(x, y); if (j < 0 || f.tank[j] === FAR && i >= 0 && f.tank[i] < FAR) return false; e.x = x; e.y = y; m -= q; } return true; }
export function heading(g, e) { const f = g.field, G = e.gate >= 0 ? f.gates[e.gate] : null; if (!f.down(G ? G.far : f.tank, e.x, e.y, dir)) { const t = g.map.tank, l = dist(e, t) || 1; dir.x = (t.x-e.x)/l; dir.y = (t.y-e.y)/l; } return dir; }
export function walk(g, e, v) {
  const r = g.roam, b = e.b, f = g.field, t = g.map.tank;
  if (e.target) { if (e.target.ko) e.target = null; else { const q = dist(e, e.target); if (q > 5.5) { step(g, e, (e.target.x-e.x)/q, (e.target.y-e.y)/q, v) || (e.x += (e.target.x-e.x)/q*v, e.y += (e.target.y-e.y)/q*v); return; } if (e.atk <= 0) { e.atk = b.AttackSeconds; g.hurtTower(e.target, b.TowerDamage*g.force(e)); } return; } }
  if (aggro(g, e)) return;
  const q = dist(e, t); if (q < 14) { if (e.atk <= 0) { e.atk = b.AttackSeconds; g.hurtTank(b.TankDamage*g.force(e), e.type); } return; }
  if (e.gate >= 0) { const G = f.gates[e.gate]; if (D2(e, G) < 196) { if (e.pack && g.rand() < 0.5) {} e.gate = e.pack?.next === undefined ? (e.pack ? e.pack.next = g.rand() < r.wander ? (e.gate + (g.rand() < 0.5 ? 1 : GATES - 1)*(1 + Math.floor(g.rand()*2))) % GATES : -1 : -1) : e.changed ? -1 : e.pack.next; e.changed = true; } }
  heading(g, e); const a = r.sway*Math.sin(g.t*0.9 + e.sway) + 0.25*Math.sin(g.t*0.4 + e.off*3), c = Math.cos(a), s = Math.sin(a), x = dir.x, y = dir.y;
  if (g.t >= (e.look ?? 0)) { e.slowWay = e.been && dist(e, e.been) < v*3; e.been = {x: e.x, y: e.y}; e.look = g.t + 3; } // hardly moved in 3 s: from square to square until it works again
  if (e.slowWay && f.next(e.gate >= 0 ? f.gates[e.gate].far : f.tank, e.x, e.y, dir)) { e.x += dir.x*v; e.y += dir.y*v; return; }
  if (!step(g, e, x*c - y*s, x*s + y*c, v)) step(g, e, x, y, v);
}
// Tower breakers and big bosses turn on a tower they come close to. Everybody else leaves towers alone
export function aggro(g, e) { const see = g.roam.aggro[e.type]; if (!see || ((g.t*4 + e.atk*8 | 0) & 1)) return false; let best = null, q = see*see; for (const tw of g.towers) if (!tw.ko) { const d = D2(tw, e); if (d < q) { q = d; best = tw; } } e.target = best; return !!best; }
// Everybody who isn't hunting the car still hits it when it's in reach. The hit lands 0.6 s later, so driving past fast is safe and standing in a crowd isn't
export function touch(g, e) {
  const c = g.car, b = e.b, t = g.t; if (e.boss || b.CarDamage <= 0 || b.FirstTarget === 'Car' || g.inAir(e) || t < e.aggroUntil) { e.hitAt = 0; return false; }
  if (e.hitAt) { if (t < e.hitAt) return true; e.hitAt = 0; if (dist(e, c) < b.AttackRange + 2.1 && !g.airborne()) g.hurtCar(b.CarDamage*g.force(e), e.type + ' beside'); return false; }
  if (e.atk > 0 || dist(e, c) >= b.AttackRange + 1.1 || g.airborne()) return false;
  if (g.touchT !== t) { g.touchT = t; g.touching = 0; for (const o of g.enemies) if (o.hitAt || o.swing) g.touching++; } if (g.touching >= g.R.CarHitLimit) return false;
  g.touching++; e.hitAt = t + 0.6; e.atk = b.AttackSeconds; return true;
}
// Back the way they came
export function shove(g, e, m) { if (!e.free) { e.s = Math.max(0, e.s - m); return; } heading(g, e); step(g, e, -dir.x, -dir.y, m); }
export function toStart(g, e) { e.s = 0; e.target = null; e.changed = false; if (g.roam) { e.free = false; plan(g, e, {}); } }
// The stretch behind somebody, as points: along the road, or straight back for a roamer
export function behind(g, e, length, ahead = 3) {
  const out = []; if (!e.free) { const r = g.map.roads[e.road]; for (let q = e.s + ahead; q >= Math.max(0, e.s - length); q -= 4) { const i = Math.max(0, Math.min(r.len, Math.round(q))); out.push({x: r.px[i], y: r.py[i]}); } return out; }
  heading(g, e); for (let q = -ahead; q <= length; q += 4) out.push({x: e.x - dir.x*q, y: e.y - dir.y*q}); return out;
}
export function onStretch(g, pts, half) { const out = [], h = half*half; for (const e of g.enemies) { if (e.dead || e.hidden || e.fly) continue; for (const p of pts) if (D2(p, e) < h) { out.push(e); break; } } return out; }
// What used to be "the whole road": the thickest crowd a tower can still see, and everyone around it
export function bigCrowd(g, tw, reach) {
  const R = g.roam.crowdR, l = g.near(tw, reach + 20); let best = null, n = 0; for (let i = 0; i < 10 && l.length; i++) { const e = l[Math.floor(g.rand()*l.length)]; let k = 0; for (const o of g.near(e, R)) k += Math.min(o.hp, o.max*3); if (k > n) { n = k; best = e; } } return best ? g.near(best, R) : [];
}
// Where people walk on this map, for players who choose a square: how much of the traffic a circle sees
const heats = new Map();
export function traffic(g, roads) {
  const r = g.roam, w = Math.max(1, Math.min(15, g.wave + 1)), f = fieldsFor(g.o.map ?? 'Coast', g.map, w, r.ring), key = [g.map.info.Name, roads, f.level, JSON.stringify(r)].join('|'); if (heats.has(key)) return heats.get(key);
  const keep = {rand: g.rand, enemies: g.enemies, field: g.field, wave: g.wave, towers: g.towers, t: g.t, tank: g.tank, over: g.over, tb: g.stats.tankBy}; let seed = 7; g.rand = () => (seed = seed*16807 % 2147483647)/2147483647; g.field = f; g.enemies = []; g.towers = []; g.tank = 1e12; g.stats.tankBy = {}; g.wave = Math.max(5, w);
  const paths = []; for (let k = 0; k < 60*roads; k++) { const e = g.spawn('Surfer', k % roads, 0, (g.rand()-0.5)*8, 1, null, {}); const p = []; for (let s = 0; s < 260; s++) { g.t += 0.5; const v = 2; if (e.free) walk(g, e, v); else { if (e.s >= e.leaveAt) goFree(g, e); e.s += v; if (e.s > g.map.roads[e.road].len) break; g.place(e); } if (dist(e, g.map.tank) < 15) break; if (s % 4 === 0) p.push({x: e.x, y: e.y, late: 0.5 + Math.max(0, 1 - left(g, e)/300)}); } paths.push(p); }
  Object.assign(g, {rand: keep.rand, enemies: keep.enemies, field: keep.field, wave: keep.wave, towers: keep.towers, t: keep.t, tank: keep.tank, over: keep.over}); g.stats.tankBy = keep.tb; heats.set(key, paths); return paths;
}
