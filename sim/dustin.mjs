// Dustin, the vacuum cleaner that brings in all XP, as Dustin.cpp plays him. His numbers are in data/surprises.csv. The option dustin changes some of them ({share: 1}) or leaves him out (false).
const D2 = (a, b) => (a.x-b.x)**2 + (a.y-b.y)**2;
export function setup(g) {
  if (g.o.dustin === false) return; const row = n => g.d.surprises.find(r => r.Name === 'Dustin' + n).Value;
  g.dustin = {first: row('FirstWave'), rest: row('Rest'), chance: row('Chance'), stay: row('StaySeconds'), share: row('FadedShare'), ...g.o.dustin, last: 0, at: null, comes: null, faded: 0}; Object.assign(g.stats, {dustinCame: 0, dustinMet: 0, dustinXp: 0, dustinFaded: 0});
}
export function newWave(g) { const q = g.dustin; if (!q || q.at || g.wave < q.first || q.last && g.wave - q.last <= q.rest) return; q.comes = g.rand() < q.chance ? g.t + 5 + 25*g.rand() : null; }
export const faded = (g, xp) => { if (g.dustin) g.dustin.faded += xp; };
// Beside a road that is open, 9 to 24 m from its middle, away from the tank and the car.
function place(g) { const open = g.scale(g.wave).roads; for (let i = 0; i < 50; i++) { const r = g.map.roads[Math.floor(g.rand()*open)], s = Math.floor(25 + g.rand()*(r.len - 45)), off = (9 + 15*g.rand())*(g.rand() < 0.5 ? -1 : 1), p = {x: r.px[s] + r.nx[s]*off, y: r.py[s] + r.ny[s]*off}; if (D2(p, g.map.tank) > 1600 && D2(p, g.car) > 2500) return p; } return null; }
export function step(g) {
  const q = g.dustin, t = g.t, st = g.stats; if (!q) return;
  if (q.comes && t >= q.comes) { q.comes = null; const p = place(g); if (p) { q.at = {...p, until: t + q.stay}; q.last = g.wave; st.dustinCame++; } }
  if (!q.at) return; if (t > q.at.until) { q.at = null; return; }
  if (D2(q.at, g.car) > 25) return;
  let xp = q.faded*q.share; st.dustinFaded += xp; g.drops = g.drops.filter(p => { if (!p.snack) xp += p.xp; return p.snack; });
  g.xp += xp; st.xpDrop += xp; st.dustinXp += xp; st.dustinMet++; q.faded = 0; q.at = null;
}
// Worth a trip like a chest, as the robots in the game see it.
export function want(g, style, v, offer) { const p = g.dustin?.at; if (!p) return; const eta = Math.sqrt(D2(p, g.car))/v; if (g.t + eta < p.until) offer((style.chest + style.xp)*2/(1 + eta/10), p); }
