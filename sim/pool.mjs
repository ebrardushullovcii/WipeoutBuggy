// Runs many rounds on two worker threads (WORKERS=3 for more). ALL=1 also offers the weapons that aren't ready yet. CAR=today or full upgrades the car, and CAR=10-0-0-5 sets the levels of engine, suspension, tires and armor. Every round has its own seed, so results are the same on any computer.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'; import os from 'node:os'; import { load } from './load.mjs'; import { playRound } from './players.mjs'; import { bench } from './bench.mjs'; import { duel } from './duel.mjs'; import { career } from './career.mjs'; import { journey } from './journey.mjs';
// MAP=Redwater plays on the second map, with its own waves and bosses.
// READY=11 or 15 plays as if these weapons worked in the game already, whatever the Ready column says. A list of names works too. READY=now is the column.
const FIRST = ['PersonalWave', 'SharkPack', 'BeachBall', 'CoconutMortar', 'RubberDuckArmy', 'BoomerangSurfboard'], ELEVEN = [...FIRST, 'WhaleDrop', 'TornadoDrift', 'BubbleBlower', 'MeteorLanding', 'FireTrail'], SUPERS = ['Pinball', 'Tsunami', 'Sharknado', 'NuclearDucks', 'MeteorShower', 'FireTornado'];
export const SETS = {6: [...FIRST, 'Pinball'], 11: [...ELEVEN, ...SUPERS], 15: [...ELEVEN, 'LoudSpeakers', 'DiscoBall', 'HarpoonChain', 'GiantOctopus', ...SUPERS]};
const withReady = (d, ready) => { const names = new Set(SETS[ready] ?? ready.split(',')), c = structuredClone(d); for (const t of [c.weapons, c.super_weapons]) for (const r of t) r.Ready = names.has(r.Name); return c; };
if (!isMainThread) {
  const d = load(), sets = {now: d};
  parentPort.on('message', m => { if (!m) process.exit(0);
    const own = sets[m.o.ready] ??= withReady(d, String(m.o.ready)); let data = own; if (m.o.tweak) { data = structuredClone(own); for (const [t, n, c, v] of m.o.tweak) for (const r of data[t]) if (n === '*' || r.Name === n) r[c] = typeof v === 'string' && v[0] === '*' ? r[c]*Number(v.slice(1)) : v; data.bossMove = {}; for (const b of data.boss_moves) (data.bossMove[b.Boss] ??= {})[b.Stat] = b.Value; }
    data.rule = {...Object.fromEntries(data.rules.map(r => [r.Name, r.Value])), ...m.o.rules};
    parentPort.postMessage({i: m.i, r: m.o.bench ? bench(data, m.o) : m.o.duel ? duel(data, m.o) : m.o.career ? career(data, m.o) : m.o.journey ? journey(data, m.o) : playRound(data, m.o)}); });
}
export function runAll(jobs, workers = +(process.env.WORKERS ?? 2)) {
  os.setPriority(os.constants.priority.PRIORITY_LOW); // other work on the computer goes first
  return new Promise((ok, bad) => { const out = Array(jobs.length); let next = 0, done = 0; if (!jobs.length) return ok(out);
    for (let k = 0; k < Math.min(workers, jobs.length); k++) { const w = new Worker(new URL(import.meta.url), {resourceLimits: {maxOldGenerationSizeMb: 160}}); const give = () => { if (next < jobs.length) { w.postMessage({i: next, o: {allWeapons: !!process.env.ALL, garage: process.env.CAR ?? 'new', ready: process.env.READY ?? 'now', map: process.env.MAP, ...jobs[next]}}); next++; } else w.postMessage(null); };
      w.on('message', m => { out[m.i] = m.r; done++; if (done === jobs.length) ok(out); give(); }); w.on('error', bad); give(); } });
}
