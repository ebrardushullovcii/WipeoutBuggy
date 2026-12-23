// Runs many rounds on two worker threads (WORKERS=3 for more). ALL=1 also offers the weapons that aren't ready yet. CAR=today or full upgrades the car, and CAR=10-0-0-5 sets the levels of engine, suspension, tires and armor. Every round has its own seed, so results are the same on any computer.
import { Worker, isMainThread, parentPort, workerData } from 'node:worker_threads'; import os from 'node:os'; import { load } from './load.mjs'; import { playRound } from './players.mjs'; import { bench } from './bench.mjs'; import { career } from './career.mjs';
if (!isMainThread) {
  const d = load();
  parentPort.on('message', m => { if (!m) process.exit(0);
    let data = d; if (m.o.tweak) { data = structuredClone(d); for (const [t, n, c, v] of m.o.tweak) for (const r of data[t]) if (n === '*' || r.Name === n) r[c] = typeof v === 'string' && v[0] === '*' ? r[c]*Number(v.slice(1)) : v; }
    data.rule = Object.fromEntries(data.rules.map(r => [r.Name, r.Value]));
    parentPort.postMessage({i: m.i, r: m.o.bench ? bench(data, m.o) : m.o.career ? career(data, m.o) : playRound(data, m.o)}); });
}
export function runAll(jobs, workers = +(process.env.WORKERS ?? 2)) {
  os.setPriority(os.constants.priority.PRIORITY_LOW); // other work on the computer goes first
  return new Promise((ok, bad) => { const out = Array(jobs.length); let next = 0, done = 0; if (!jobs.length) return ok(out);
    for (let k = 0; k < Math.min(workers, jobs.length); k++) { const w = new Worker(new URL(import.meta.url), {resourceLimits: {maxOldGenerationSizeMb: 160}}); const give = () => { if (next < jobs.length) { w.postMessage({i: next, o: {allWeapons: !!process.env.ALL, garage: process.env.CAR ?? 'new', ...jobs[next]}}); next++; } else w.postMessage(null); };
      w.on('message', m => { out[m.i] = m.r; done++; if (done === jobs.length) ok(out); give(); }); w.on('error', bad); give(); } });
}
