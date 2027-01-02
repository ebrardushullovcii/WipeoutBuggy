// A whole save game, evening by evening: maps, races, stars, garage points, cars, towers and drivers. evenings.mjs runs many of these.
import { PARTS, LEVELS, TODAY, same } from './car.mjs'; import { playRound } from './players.mjs'; import { points } from './career.mjs'; import { rng } from './game.mjs';
const EVENING = 45, BUILDING = 1.25, MENUS = 1.5, RACE = 3; // minutes. BUILDING: pausing to build makes a round this much longer
const DAM = {map: 'Redwater', healthMult: 1.12}, DAM_FINAL = true; // false plays the dam as a harder Redwater
const MAPS = ['Coast', 'Redwater', 'Dam'], LEVEL = ['Easy', 'Medium', 'Hard'];
// Chance per evening to manage a challenge the simulation can't play, once somebody goes for it. Guesses for an average player.
const TRY = {SeaDives: 0.8, IdleWave: 0.7, JumpsInARow: 0.35, PlacesInOneRound: 0.4, BossLandings: 0.5}, WHEELS = 4, WHEEL_FOUND = 0.2;
export function journey(d, o) {
  const rand = rng(o.seed*977), p = Object.fromEntries(d.garage_points.map(r => [r.Name, r.Points])), have = same(0), stars = new Set(), got = new Set(), album = new Set(), needs = Object.fromEntries(d.unlocks.filter(u => u.Kind === 'Map').map(u => [u.Unlocks, d.rule.StarsForMap])), log = []; let bank = 0, extra = 0, open = 1, raced = 0, wheels = 0, drift = 0, knights = 0, lost = 0, n = 0, clock = 0, earned = 0;
  const others = {}, skill = o.skill ?? 0.5, levels = () => PARTS.reduce((q, x) => q + have[x], 0), starsOn = m => [...stars].filter(s => s.startsWith(m + ' ')).length;
  const cars = d.cars.filter(c => c.UnlockCost > 0).sort((a, b) => a.UnlockCost - b.UnlockCost), cost = x => have[x] < LEVELS ? d.garage_upgrades.find(u => u.Car === 'Buggy' && u.Part === x && u.Level === have[x] + 1).Cost : Infinity;
  for (let evening = 1; clock < o.hours*60; evening++) {
    const fresh = [], add = (kind, name) => { if (!got.has(name)) { got.add(name); fresh.push(`${kind} ${name}`); } }, before = levels() + extra; let left = EVENING, first = true; const tried = d.unlocks.filter(u => u.Kind === 'Driver' && TRY[u.Needs] && !got.has(u.Unlocks) && MAPS.indexOf(u.OpensWith) < open); const goal = tried[Math.floor(rand()*tried.length)];
    // Somebody with less than 20 minutes left doesn't start another round.
    while (left >= 20 || first) {
      first = false; n++;
      // The next map first, then the missing stars: medium everywhere, then hard, then endless. After two losses in a row one step easier.
      const plan = []; for (let m = 0; m < open; m++) for (const [k, l] of LEVEL.entries()) if (!stars.has(`${MAPS[m]} ${l}`)) plan.push({m, l, order: k < 2 ? -m : 10*k + m}); plan.sort((a, b) => a.order - b.order);
      let next = o.climbs === false ? plan.find(x => x.l === 'Easy') ?? (levels() >= 20 ? plan.find(x => x.l === 'Medium') : null) ?? {m: Math.floor(rand()*open), l: 'Easy'} : plan.find(x => x.l === 'Medium') ?? plan.find(x => x.l === 'Hard') ?? {m: Math.floor(rand()*open), l: rand() < 0.5 ? 'Hard' : 'Medium'};
      if (lost >= 2 && next.l !== 'Easy') next = {...next, l: LEVEL[LEVEL.indexOf(next.l) - 1]};
      const map = MAPS[next.m], endless = !stars.has(`${map} Endless`) && (starsOn(map) > 0 || rand() < 0.3) && left > 30, where = map === 'Dam' && !DAM_FINAL ? DAM : {map}, r = playRound(d, {...where, garage: PARTS.map(x => have[x]).join('-'), difficulty: next.l, style: ['car', 'mixed', 'tower'][(o.seed + n) % 3], skill, seed: o.seed*1000 + n, allWeapons: true, extraWaves: endless ? 5 : left > 38 && rand() < 0.25 ? 12 : 0}); // later on people also stay in endless mode for fun
      const before = starsOn(map), won = r.won, new1 = won && !stars.has(`${map} ${next.l}`), pay = points(d, next.l, r, new1); bank += pay; earned += pay; lost = won ? 0 : lost + 1;
      if (won) { for (let k = 0; k <= LEVEL.indexOf(next.l); k++) stars.add(`${map} ${LEVEL[k]}`); if (endless && !r.over) stars.add(`${map} Endless`); if (before === 0) add('map won', map); }
      for (const w of new Set(r.stats.waves.flatMap(v => Object.keys(v.own)).concat(Object.keys(r.weapons)))) if (d.super_weapons.some(s => s.Name === w) && !album.has(w)) { album.add(w); add('sticker', w); bank += p.NewSticker; earned += p.NewSticker; }
      for (const w of r.stats.mergedNames ?? []) if (!album.has(w)) { album.add(w); add('sticker', w); bank += p.NewSticker; earned += p.NewSticker; }
      left -= r.minutes*BUILDING + MENUS; drift += r.stats.drifted; knights += r.stats.knights;
      const done = {DriftSeconds: drift, KnightsRammed: knights, DropsInOneRound: r.stats.dropsTaken, WinWithRepairs: won && r.stats.repairs <= 1 ? 99 : 0};
      for (const u of d.unlocks) if (u.Kind === 'Driver' && MAPS.indexOf(u.OpensWith) < open && done[u.Needs] >= u.Amount) add('driver', u.Unlocks);
      if (wheels < WHEELS && rand() < WHEEL_FOUND && wheels < open + (raced > 0)) { wheels++; if (wheels === WHEELS) add('secret car', 'ShoppingCart'); } if (rand() < 0.08) add('secret tower', 'Gnorman');
      for (const u of d.unlocks) if (u.Kind === 'Tower' && stars.size >= u.Amount) add('tower', u.Unlocks);
      // A win opens the next map, and most players try the new course in the race club once or twice
      for (let k = 0; k < 2 && open < 3 && starsOn(MAPS[open-1]) > 0 && starsOn(MAPS[open - 1]) >= needs[MAPS[open]]; k++) { open++; bank += p.NewMap; earned += p.NewMap; add('new map', MAPS[open-1]); left -= RACE + 0.5; const w = rand() < 0.35 + 0.45*levels()/40; const pay = p.RaceFinish + p.RaceStyleHit*Math.min(p.RaceMostStyleHits, Math.round(2 + 6*rand())) + (w ? p.RaceWin + p.RaceFirstWin : 0); bank += pay; earned += pay; if (w) raced++; }
      // Whoever has another car also takes it for a drive now and then, and buys it a level or two while they are cheap.
      for (let k = 0; k < 2; k++) { let best = null; for (const c of cars) if (got.has(c.Name)) for (const x of PARTS) { const l = (others[c.Name] ??= same(0))[x], u = l < LEVELS && d.garage_upgrades.find(u => u.Car === c.Name && u.Part === x && u.Level === l + 1); if (u && (!best || u.Cost < best.Cost)) best = u; } if (!best || best.Cost > 300 || best.Cost > bank) break; bank -= best.Cost; others[best.Car][best.Part]++; extra++; }
      // The garage: 14 levels first, then the first car, then today's buggy, then cars and levels in turns
      for (;;) { const car = cars.find(c => !got.has(c.Name)), l = levels(), saving = car && (l >= 14 && cars.indexOf(car) === 0 || l >= 26 && cars.indexOf(car) === 1 || l >= 32 && cars.indexOf(car) === 2 || l >= 38), short = PARTS.filter(x => have[x] < TODAY[x]), x = (short.length ? short : PARTS).reduce((a, b) => cost(b) < cost(a) ? b : a);
        if (saving) { if (bank < car.UnlockCost) break; bank -= car.UnlockCost; add('car', car.Name); } else { if (cost(x) > bank) break; bank -= cost(x); have[x]++; } }
      if (left < 20) break;
    }
    if (goal && rand() < TRY[goal.Needs]) add('driver', goal.Unlocks);
    clock += EVENING - left; log.push({evening, hours: clock/60, fresh, levels: levels(), up: levels() + extra - before, extra, stars: stars.size, stickers: album.size, rounds: n, bank, earned, have: [...got]});
  }
  return log;
}
