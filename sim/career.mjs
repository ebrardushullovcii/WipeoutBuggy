// Plays round after round with the same car, earns garage points and spends them. How long until the car is finished?
// progress.mjs runs many of these.
import { PARTS, LEVELS, TODAY, same } from './car.mjs'; import { playRound } from './players.mjs'; import { rng } from './game.mjs';
export function points(d, difficulty, r, firstWin) {
  const p = d.points ??= Object.fromEntries(d.garage_points.map(r => [r.Name, r.Points])), last = 15, w = r.wave - (r.over ? 1 : 0), extra = Math.max(0, w - last);
  return Math.round(d.difficulty[difficulty].GaragePoints * ((w ? p.RoundPlayed : 0) + p.WaveCleared*Math.min(last, w) + (w >= 8 ? p.MidBoss : 0) + (r.won ? p.EndBoss + p.Win : 0) + (firstWin ? p.FirstWinOnMap : 0) + extra*p.EndlessWave + Math.floor(extra/5)*p.EndlessEveryFive));
}
// plan: a part to finish first, or 'mix' for whatever is cheapest. climbs: Medium until the first win, then Hard, and back to Medium for one round after losing twice in a row on Hard.
// today: whatever is cheapest, but up to the 65% buggy first.
// races: after winning a map you race for the next one, and there's a race just for fun after every third round.
// Nobody has raced yet, so the chance to win is a guess: 35% in a new car, about 65% in today's and 80% in a full one. Later maps are played as if they were the coast.
const RACES = 4, RACE_MINUTES = 3;
export function career(d, o) {
  const have = same(0), log = [], won = new Set(); let bank = 0, bad = 0, races = 0, maps = 0, raced = 0; const p = Object.fromEntries(d.garage_points.map(r => [r.Name, r.Points])), rand = rng(o.seed);
  const race = first => { races++; raced++; const all = PARTS.reduce((q, x) => q + have[x], 0)/40, win = rand() < 0.35 + 0.45*all; bank += p.RaceFinish + p.RaceStyleHit*Math.min(p.RaceMostStyleHits, Math.round(2 + 6*rand())) + (win ? p.RaceWin + (first ? p.RaceFirstWin : 0) : 0); return win; };
  const cost = x => have[x] < LEVELS ? d.garage_upgrades.find(u => u.Car === (o.car ?? 'Buggy') && u.Part === x && u.Level === have[x] + 1).Cost : Infinity;
  for (let n = 1; n <= 80 && PARTS.some(p => have[p] < LEVELS); n++) {
    let difficulty = o.level; if (o.level === 'climbs') { difficulty = won.has('Medium') && bad < 2 && (!o.races || maps >= RACES) ? 'Hard' : 'Medium'; }
    const style = ['car', 'mixed', 'tower'][(o.seed + n) % 3], r = playRound(d, {car: o.car, garage: PARTS.map(p => have[p]).join('-'), difficulty, style, skill: o.skill, seed: o.seed*1000 + n});
    const first = r.won && !won.has(difficulty), got = points(d, difficulty, r, first); if (r.won) won.add(difficulty); bad = difficulty === 'Hard' && !r.won ? bad + 1 : 0; bank += got; let bought = 0; raced = 0;
    if (o.races) { if (maps < RACES && won.size) { for (let k = 0; k < 3; k++) if (race(true)) { maps++; won.clear(); bad = 0; break; } } else if (n % 3 === 0) race(false); }
    for (;;) { const short = PARTS.filter(p => have[p] < TODAY[p]), from = o.plan === 'today' && short.length ? short : PARTS, p = have[o.plan] < LEVELS ? o.plan : from.reduce((a, b) => cost(b) < cost(a) ? b : a); if (cost(p) > bank) break; bank -= cost(p); have[p]++; bought++; }
    log.push({difficulty, won: !!r.won, got, bought, levels: PARTS.reduce((q, p) => q + have[p], 0), today: PARTS.every(p => have[p] >= TODAY[p]), races, maps, minutes: r.minutes + raced*RACE_MINUTES});
  }
  return log;
}
