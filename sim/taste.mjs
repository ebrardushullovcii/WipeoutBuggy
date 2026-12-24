// Every weapon picks its targets in its own way, like in the game. game.mjs asks here.
const D2 = (a, b) => (a.x-b.x)**2 + (a.y-b.y)**2, few = (g, l, n) => { if (l.length <= n) return l; const out = []; for (let i = 0; i < n; i++) out.push(l[Math.floor(g.rand()*l.length)]); return out; };
const best = (l, f) => { let b = null, m = -Infinity; for (const e of l) { const v = f(e); if (v > m) { m = v; b = e; } } return b; };
// One surfer out of those in reach. used: who was picked already by the same shot
const ONE = {
  SharkPack: (g, l) => best(few(g, l, 14), e => -g.near(e, 4).length),                 // loners
  BubbleBlower: (g, l) => best(l, e => -D2(e, g.map.tank)),                            // whoever is closest to the tank
  GiantOctopus: (g, l) => best(l, e => -D2(e, g.car)),                                 // whoever is closest to the car
  HarpoonChain: (g, l) => best(l, e => (e.fly || e.b.FirstTarget === 'Tower' ? 1e6 : 0) + D2(e, g.car)), // kites and tower breakers, then the farthest
};
export function pick(g, w, l, used) { const free = l.filter(e => !e.dead && !used.has(e)), from = free.length ? free : l, e = ONE[w] ? ONE[w](g, from) : from[Math.floor(g.rand()*from.length)]; used.add(e); return e; }
// The thickest group, for beach ball and Pinball, also at every bounce
export const thickest = (g, l, r) => best(few(g, l, 10), e => g.near(e, Math.max(r, 2)).length);
// The boomerang flies where the line is fullest
export const fullest = (g, l, reach, width) => best(few(g, l, 8), e => g.line(g.car, e, reach, width).length);
// The whale falls where the most health stands
export const heaviest = (g, l, r) => best(few(g, l, 10), e => g.near(e, r).reduce((q, k) => q + k.hp, 0));
// The beach ball grows by 2.5% for every 50 hits, up to twice its size
export const grownBall = (g, w) => w === 'BeachBall' ? Math.min(2, 1 + 0.025*Math.floor((g.stats.struck.BeachBall ?? 0)/50)) : 1;
// Whoever hits the car sets off two ducks right away
export function ducksHitBack(g) { const c = g.car, lv = c.weapons.RubberDuckArmy; if (!lv || g.t < (c.duckRest ?? 0)) return; c.duckRest = g.t + 0.8; const L = g.d.weaponLevel.RubberDuckArmy[lv], info = g.d.weapon.RubberDuckArmy, area = 1 + c.s.Area; for (let i = 0; i < 2; i++) for (const e of g.near(c, L.Radius*area)) if (!g.inAir(e)) g.strike(e, L.Damage, 'RubberDuckArmy', info, L); }
