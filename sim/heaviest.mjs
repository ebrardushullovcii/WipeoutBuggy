// Measures the heaviest moments per second across maps, difficulties, skills, styles, normal and endless rounds.
// Use: nice -n 15 node sim/heaviest.mjs [out.json]
// Runs at most 3 worker threads at low priority.
import { Worker, isMainThread, parentPort } from 'node:worker_threads';
import fs from 'node:fs';
import os from 'node:os';
import { load } from './load.mjs';
import { Round, DT } from './game.mjs';
import { Brain } from './players.mjs';

const ENEMY_KINDS = ['Surfer', 'SmallSurfer', 'TowerBreaker', 'CarHunter', 'KiteSurfer', 'CrowdCarrier'];
const BOSS_KINDS = ['SurfVan', 'KiteCaptain', 'BoardGiant', 'SharkRider', 'SurferKing'];

function maxClusters(enemies) {
  const n = enemies.length;
  if (n <= 1) return [n, n];
  const r = 25, r15sq = 225, r25sq = 625;
  const inv = 1 / r;
  const grid = new Map();
  const keys = new Int32Array(n * 2);
  for (let i = 0; i < n; i++) {
    const e = enemies[i];
    const gx = Math.floor(e.x * inv);
    const gy = Math.floor(e.y * inv);
    keys[i * 2] = gx;
    keys[i * 2 + 1] = gy;
    const k = gx * 65536 + gy;
    let bucket = grid.get(k);
    if (!bucket) { bucket = []; grid.set(k, bucket); }
    bucket.push(e);
  }
  let best15 = 0, best25 = 0;
  for (let i = 0; i < n; i++) {
    const e = enemies[i];
    const gx = keys[i * 2], gy = keys[i * 2 + 1];
    let c15 = 0, c25 = 0;
    for (let dx = -1; dx <= 1; dx++) {
      for (let dy = -1; dy <= 1; dy++) {
        const bucket = grid.get((gx + dx) * 65536 + (gy + dy));
        if (!bucket) continue;
        for (let j = 0; j < bucket.length; j++) {
          const o = bucket[j];
          const xx = o.x - e.x, yy = o.y - e.y, d2 = xx * xx + yy * yy;
          if (d2 <= r25sq) {
            c25++;
            if (d2 <= r15sq) c15++;
          }
        }
      }
    }
    if (c15 > best15) best15 = c15;
    if (c25 > best25) best25 = c25;
  }
  return [best15, best25];
}

function runJob(d, job) {
  const g = new Round(d, job);
  const brainOpts = { ...(job.brain ?? {}) };
  const brain = new Brain(g, job.style, brainOpts);
  g.brain = brain;

  // For endless mode, mirror docs/endless.md rules: both paths to tier 6 after wave 15, clear merged weapon block on win
  const lastNormal = d.wave_scaling.filter(w => w.Mode === g.mode).length;
  if (job.extraWaves > 0) {
    const origNext = brain.next.bind(brain);
    const origNextFree = brain.nextFree.bind(brain);
    brain.next = (game, tw) => {
      if (game.wave > lastNormal) {
        const m = brain.path[tw.type], o = m === 'a' ? 'b' : 'a';
        if (tw[m] < 6) return { tw, p: m };
        if (tw[o] < 6) return { tw, p: o };
        return null;
      }
      return origNext(game, tw);
    };
    brain.nextFree = (game, tw) => {
      if (game.wave > lastNormal) {
        const m = brain.path[tw.type], o = m === 'a' ? 'b' : 'a';
        return tw[m] < 6 ? { tw, p: m } : tw[o] < 6 ? { tw, p: o } : null;
      }
      return origNextFree(game, tw);
    };
  }

  let prevFired = {};
  let clearedMerged = false;
  const recentTotal = [];
  const recentByWeapon = {};
  const weaponSecOwned = {};
  const weaponTotalFired = {};
  const weaponPeak1s = {};
  const weaponPeak5s = {};

  // Per-round peaks (split into normal <=15 and endless >15)
  const mkPeak = () => ({
    alive: 0, inView: 0, nearCar40: 0, nearCar20: 0, cluster15: 0, cluster25: 0,
    towers: 0, towersAlive: 0, towersView: 0, towersT6: 0, merged: 0,
    xpDrops: 0, chests: 0, zones: 0, tornadoes: 0, pools: 0, guards: 0,
    fires1s: 0, fires5s: 0, supers: 0,
    kinds: Object.fromEntries([...ENEMY_KINDS, 'Boss'].map(k => [k, 0])),
    atWave: {},
    secTotal: 0,
    sec100: 0, sec200: 0, sec300: 0, sec400: 0, sec450: 0,
    secView100: 0, secView200: 0,
    secCluster40: 0, secCluster80: 0, secCluster120: 0,
  });

  const normal = mkPeak();
  const endless = mkPeak();
  const perWave = {}; // wave -> peak stats

  const bump = (bucket, key, val, wave) => {
    if (val > bucket[key]) {
      bucket[key] = val;
      bucket.atWave[key] = wave;
    }
  };

  const origLook = g.look.bind(g);
  g.look = () => {
    origLook();
    // Always sync prevFired even during between-wave breathers so idle fires (e.g. Ghost/Link) never lump into the next wave's first second.
    if (g.clear()) {
      for (const wn of Object.keys(g.car.weapons)) prevFired[wn] = g.stats.fired[wn] ?? 0;
      recentTotal.length = 0;
      for (const k of Object.keys(recentByWeapon)) recentByWeapon[k].length = 0;
      return;
    }
    const w = g.wave;
    const isEndless = w > lastNormal;
    if (isEndless && !clearedMerged) { clearedMerged = true; g.car.merged?.clear(); }
    const B = isEndless ? endless : normal;
    const W = (perWave[w] ??= {
      sec: 0, alive: 0, inView: 0, nearCar40: 0, nearCar20: 0,
      cluster15: 0, cluster25: 0, towers: 0, towersView: 0, merged: 0,
      fires1s: 0, zones: 0, xpDrops: 0,
      kinds: Object.fromEntries([...ENEMY_KINDS, 'Boss'].map(k => [k, 0])),
    });

    const c = g.car;
    const seen = p => {
      const x = p.x - c.x, y = p.y - c.y, l = Math.hypot(x, y);
      return l < 120 && (l < 12 || (x * c.dx + y * c.dy) / l > 0.62);
    };

    const alive = g.enemies.length;
    let inView = 0, nearCar40 = 0, nearCar20 = 0;
    const kinds = { Surfer: 0, SmallSurfer: 0, TowerBreaker: 0, CarHunter: 0, KiteSurfer: 0, CrowdCarrier: 0, Boss: 0 };
    for (let i = 0; i < alive; i++) {
      const e = g.enemies[i];
      if (e.boss) kinds.Boss++;
      else if (kinds[e.type] !== undefined) kinds[e.type]++;
      if (seen(e)) inView++;
      const dx = e.x - c.x, dy = e.y - c.y, d2 = dx * dx + dy * dy;
      if (d2 <= 1600) { nearCar40++; if (d2 <= 400) nearCar20++; }
    }
    const [c15, c25] = maxClusters(g.enemies);

    const towers = g.towers.length;
    let towersAlive = 0, towersView = 0, towersT6 = 0;
    for (const tw of g.towers) {
      if (!tw.ko) towersAlive++;
      if (seen(tw)) towersView++;
      if (Math.max(tw.a, tw.b) >= 6) towersT6++;
    }
    const merged = g.merged.length;
    const xpDrops = g.drops.length;
    const chests = g.chests.length;
    const zones = g.zones.length;
    const tornadoes = g.tornadoes.length;
    const pools = g.pools.length;
    const guards = g.guards.length;

    let fires1s = 0;
    const owned = Object.keys(c.weapons);
    let supers = 0;
    for (const wn of owned) {
      if (d.weapon[wn]?.Kind === 'Super') supers++;
      weaponSecOwned[wn] = (weaponSecOwned[wn] ?? 0) + 1;
      const nowF = g.stats.fired[wn] ?? 0;
      const prevF = prevFired[wn] ?? 0;
      const df = nowF - prevF;
      prevFired[wn] = nowF;
      fires1s += df;
      weaponTotalFired[wn] = (weaponTotalFired[wn] ?? 0) + df;
      if (df > (weaponPeak1s[wn] ?? 0)) weaponPeak1s[wn] = df;
      const arr = (recentByWeapon[wn] ??= []);
      arr.push(df);
      if (arr.length > 5) arr.shift();
      if (arr.length === 5) {
        const s5 = arr[0] + arr[1] + arr[2] + arr[3] + arr[4];
        if (s5 > (weaponPeak5s[wn] ?? 0)) weaponPeak5s[wn] = s5;
      }
    }
    recentTotal.push(fires1s);
    if (recentTotal.length > 5) recentTotal.shift();
    const fires5s = recentTotal.length === 5 ? recentTotal.reduce((a, b) => a + b, 0) : fires1s;

    B.secTotal++;
    if (alive >= 100) B.sec100++;
    if (alive >= 200) B.sec200++;
    if (alive >= 300) B.sec300++;
    if (alive >= 400) B.sec400++;
    if (alive >= 450) B.sec450++;
    if (inView >= 100) B.secView100++;
    if (inView >= 200) B.secView200++;
    if (c15 >= 40) B.secCluster40++;
    if (c15 >= 80) B.secCluster80++;
    if (c15 >= 120) B.secCluster120++;

    bump(B, 'alive', alive, w);
    bump(B, 'inView', inView, w);
    bump(B, 'nearCar40', nearCar40, w);
    bump(B, 'nearCar20', nearCar20, w);
    bump(B, 'cluster15', c15, w);
    bump(B, 'cluster25', c25, w);
    bump(B, 'towers', towers, w);
    bump(B, 'towersAlive', towersAlive, w);
    bump(B, 'towersView', towersView, w);
    bump(B, 'towersT6', towersT6, w);
    bump(B, 'merged', merged, w);
    bump(B, 'xpDrops', xpDrops, w);
    bump(B, 'chests', chests, w);
    bump(B, 'zones', zones, w);
    bump(B, 'tornadoes', tornadoes, w);
    bump(B, 'pools', pools, w);
    bump(B, 'guards', guards, w);
    bump(B, 'fires1s', fires1s, w);
    bump(B, 'fires5s', fires5s, w);
    bump(B, 'supers', supers, w);
    for (const [k, v] of Object.entries(kinds)) {
      if (v > B.kinds[k]) { B.kinds[k] = v; B.atWave['kind_' + k] = w; }
      if (v > W.kinds[k]) W.kinds[k] = v;
    }

    W.sec++;
    if (alive > W.alive) W.alive = alive;
    if (inView > W.inView) W.inView = inView;
    if (nearCar40 > W.nearCar40) W.nearCar40 = nearCar40;
    if (nearCar20 > W.nearCar20) W.nearCar20 = nearCar20;
    if (c15 > W.cluster15) W.cluster15 = c15;
    if (c25 > W.cluster25) W.cluster25 = c25;
    if (towers > W.towers) W.towers = towers;
    if (towersView > W.towersView) W.towersView = towersView;
    if (merged > W.merged) W.merged = merged;
    if (fires1s > W.fires1s) W.fires1s = fires1s;
    if (zones > W.zones) W.zones = zones;
    if (xpDrops > W.xpDrops) W.xpDrops = xpDrops;
  };

  // Clear merged weapon block when winning if going endless
  const origPlay = g.play.bind(g);
  const res = origPlay(job.extraWaves ?? 0);

  return {
    meta: {
      suite: job.suite, map: job.map, difficulty: job.difficulty,
      skill: job.skill, style: job.style, garage: job.garage,
      allWeapons: !!job.allWeapons, extraWaves: job.extraWaves ?? 0,
      seed: job.seed,
    },
    won: res.won, over: res.over, wave: res.wave, minutes: res.minutes,
    normal, endless, perWave,
    weapons: { secOwned: weaponSecOwned, totalFired: weaponTotalFired, peak1s: weaponPeak1s, peak5s: weaponPeak5s },
  };
}

if (!isMainThread) {
  const d = load();
  parentPort.on('message', m => {
    if (!m) process.exit(0);
    // Allow all towers when requested
    let data = d;
    if (m.job.allTowers) {
      data = structuredClone(d);
      for (const t of data.towers) if (t.Name !== 'MaxVolume') t.Ready = true;
    }
    parentPort.postMessage({ i: m.i, r: runJob(data, m.job) });
  });
} else {
  os.setPriority(os.constants.priority.PRIORITY_LOW);
  const t0 = Date.now();
  const maps = ['Coast', 'Redwater', 'Dam'];
  const diffs = ['Medium', 'Hard'];
  const skills = [0.2, 0.5, 0.85];
  const styles = ['car', 'mixed', 'tower'];
  const jobs = [];
  let seed = 10001;

  // Suite 1: Normal rounds, current Ready set (216 rounds: 3 maps x 2 diffs x 3 skills x 3 styles x 4 seeds)
  for (const map of maps)
    for (const difficulty of diffs)
      for (const skill of skills)
        for (const style of styles)
          for (let k = 0; k < 4; k++) {
            const garage = k < 2 ? 'today' : 'full';
            jobs.push({ suite: 'normal_ready', map, difficulty, skill, style, garage, allWeapons: false, extraWaves: 0, seed: seed += 13 });
          }

  // Suite 2: Normal rounds, all weapons & 9 working towers & 35-tower cap on tower style (108 rounds)
  for (const map of maps)
    for (const difficulty of diffs)
      for (const skill of skills)
        for (const style of styles)
          for (let k = 0; k < 2; k++) {
            const brain = style === 'tower' ? { towerCap: 35, neighbors: true, aim: 'Any' } : { aim: 'Any' };
            jobs.push({ suite: 'normal_all', map, difficulty, skill, style, garage: 'full', allWeapons: true, allTowers: true, brain, extraWaves: 0, seed: seed += 13 });
          }

  // Suite 3: Endless rounds (up to wave 40, +25 extra waves), towerCap 35, neighbors, aim Any (108 rounds)
  for (const map of maps)
    for (const difficulty of diffs)
      for (const skill of skills)
        for (const style of styles)
          for (let k = 0; k < 2; k++) {
            const allW = k === 1;
            const brain = { towerCap: style === 'tower' ? 35 : style === 'mixed' ? 24 : 14, neighbors: true, aim: 'Any' };
            jobs.push({ suite: 'endless', map, difficulty, skill, style, garage: 'full', allWeapons: allW, allTowers: allW, brain, extraWaves: 25, seed: seed += 13 });
          }

  const workers = Math.min(3, Math.max(1, +(process.env.WORKERS ?? 3)));
  const out = await new Promise((ok, bad) => {
    const res = Array(jobs.length);
    let next = 0, done = 0;
    for (let k = 0; k < workers; k++) {
      const w = new Worker(new URL(import.meta.url), { resourceLimits: { maxOldGenerationSizeMb: 256 } });
      const give = () => {
        if (next < jobs.length) { w.postMessage({ i: next, job: jobs[next] }); next++; }
        else w.postMessage(null);
      };
      w.on('message', m => {
        res[m.i] = m.r;
        done++;
        if (done === jobs.length) ok(res);
        give();
      });
      w.on('error', bad);
      give();
    }
  });

  const d = load();
  const pct = (arr, p) => {
    if (!arr.length) return 0;
    const s = [...arr].sort((a, b) => a - b);
    return s[Math.min(s.length - 1, Math.floor(s.length * p))];
  };
  const maxOf = (arr, fn) => arr.reduce((m, x) => Math.max(m, fn(x)), 0);

  const summarize = (label, runs, field) => {
    const valid = runs.filter(r => r[field].secTotal > 0);
    const totalSec = valid.reduce((a, r) => a + r[field].secTotal, 0);
    const col = k => valid.map(r => r[field][k]);
    const kindCol = k => valid.map(r => r[field].kinds[k]);
    const maxAt = (k, isKind) => {
      let best = -1, who = null;
      for (const r of valid) {
        const v = isKind ? r[field].kinds[k] : r[field][k];
        if (v > best) { best = v; who = r; }
      }
      if (!who) return { max: 0 };
      const wk = isKind ? 'kind_' + k : k;
      return { max: best, map: who.meta.map, diff: who.meta.difficulty, wave: who.normal.atWave[wk] && field === 'normal' ? who.normal.atWave[wk] : who[field].atWave[wk], skill: who.meta.skill, style: who.meta.style };
    };
    console.log(`\n=== ${label} (${valid.length} rounds, ${totalSec} active s) ===`);
    for (const k of ['alive', 'inView', 'nearCar40', 'nearCar20', 'cluster15', 'cluster25', 'towers', 'towersView', 'towersT6', 'merged', 'xpDrops', 'zones', 'tornadoes', 'pools', 'guards', 'fires1s', 'fires5s', 'supers']) {
      const a = col(k), m = maxAt(k, false);
      const scale = k === 'fires5s' ? 0.2 : 1;
      const fmt = x => k === 'fires5s' ? (x * scale).toFixed(1) : String(x);
      console.log(`  ${k.padEnd(12)} med ${fmt(pct(a, 0.5)).padStart(5)}  p90 ${fmt(pct(a, 0.9)).padStart(5)}  p95 ${fmt(pct(a, 0.95)).padStart(5)}  max ${fmt(m.max).padStart(5)}  (${m.map} ${m.diff} W${m.wave}, skill ${m.skill} ${m.style})`);
    }
    console.log('  By enemy kind (peak simultaneous):');
    for (const k of [...ENEMY_KINDS, 'Boss']) {
      const a = kindCol(k), m = maxAt(k, true);
      console.log(`    ${k.padEnd(14)} med ${String(pct(a, 0.5)).padStart(4)}  p95 ${String(pct(a, 0.95)).padStart(4)}  max ${String(m.max).padStart(4)}  (${m.map} ${m.diff} W${m.wave})`);
    }
    const shareR = fn => (valid.filter(fn).length / Math.max(1, valid.length) * 100).toFixed(1) + '%';
    const shareS = k => (valid.reduce((a, r) => a + r[field][k], 0) / Math.max(1, totalSec) * 100).toFixed(2) + '%';
    console.log(`  Frequency: >=200 alive: ${shareR(r => r[field].alive >= 200)} rounds (${shareS('sec200')} of s) | >=300: ${shareR(r => r[field].alive >= 300)} (${shareS('sec300')}) | >=400: ${shareR(r => r[field].alive >= 400)} (${shareS('sec400')}) | 450 cap: ${shareR(r => r[field].alive >= 450)} (${shareS('sec450')})`);
    console.log(`  Crowding:  inView>=100: ${shareR(r => r[field].inView >= 100)} (${shareS('secView100')}) | inView>=200: ${shareR(r => r[field].inView >= 200)} (${shareS('secView200')}) | cluster15>=80: ${shareR(r => r[field].cluster15 >= 80)} (${shareS('secCluster80')}) | cluster15>=120: ${shareR(r => r[field].cluster15 >= 120)} (${shareS('secCluster120')})`);
  };

  const normalAll = out.filter(r => r.meta.suite !== 'endless');
  const normalReady = out.filter(r => r.meta.suite === 'normal_ready');
  const endlessRuns = out.filter(r => r.meta.suite === 'endless');
  summarize('NORMAL ROUNDS (current ready set, W1-15)', normalReady, 'normal');
  summarize('NORMAL ROUNDS (all suites W1-15)', normalAll, 'normal');
  summarize('ENDLESS ROUNDS (W16-40)', endlessRuns, 'endless');

  // Map x Difficulty x Wave peaks (normal W1-15)
  console.log('\n=== PEAK BY MAP & DIFFICULTY (NORMAL W1-15, all normal runs) ===');
  for (const map of maps) {
    for (const diff of diffs) {
      const sub = normalAll.filter(r => r.meta.map === map && r.meta.difficulty === diff);
      console.log(`\n  ${map} (${diff}, ${sub.length} rounds, wins ${sub.filter(r => r.won).length}):`);
      for (let w = 1; w <= 15; w++) {
        const ws = sub.map(r => r.perWave[w]).filter(Boolean);
        if (!ws.length) continue;
        const alive = ws.map(x => x.alive), view = ws.map(x => x.inView), c15 = ws.map(x => x.cluster15), tw = ws.map(x => x.towers);
        if (w >= 8 || Math.max(...alive) >= 120) {
          console.log(`    W${String(w).padStart(2)} (n=${String(ws.length).padStart(2)})  alive med ${String(pct(alive, 0.5)).padStart(3)} p95 ${String(pct(alive, 0.95)).padStart(3)} max ${String(Math.max(...alive)).padStart(3)}  | view p95 ${String(pct(view, 0.95)).padStart(3)} max ${String(Math.max(...view)).padStart(3)}  | cl15 p95 ${String(pct(c15, 0.95)).padStart(3)} max ${String(Math.max(...c15)).padStart(3)}  | tw med ${String(pct(tw, 0.5)).padStart(2)} max ${String(Math.max(...tw)).padStart(2)}`);
        }
      }
    }
  }

  // Skill x Style breakdown (normal)
  console.log('\n=== BY SKILL & STYLE (NORMAL W1-15) ===');
  for (const skill of skills) {
    for (const style of styles) {
      const sub = normalAll.filter(r => r.meta.skill === skill && r.meta.style === style);
      const alive = sub.map(r => r.normal.alive), tw = sub.map(r => r.normal.towers);
      console.log(`  skill ${skill.toFixed(2)} ${style.padEnd(5)}  win ${(sub.filter(r => r.won).length / sub.length * 100).toFixed(0).padStart(3)}%  alive med ${String(pct(alive, 0.5)).padStart(3)} p95 ${String(pct(alive, 0.95)).padStart(3)} max ${String(Math.max(...alive)).padStart(3)}  towers med ${String(pct(tw, 0.5)).padStart(2)} max ${String(Math.max(...tw)).padStart(2)}`);
    }
  }

  // Weapon firing rates across all runs
  console.log('\n=== WEAPON FIRING FREQUENCY (all runs, while carried) ===');
  const wSec = {}, wTot = {}, wP1 = {}, wP5 = {};
  for (const r of out) {
    for (const [wn, s] of Object.entries(r.weapons.secOwned)) wSec[wn] = (wSec[wn] ?? 0) + s;
    for (const [wn, f] of Object.entries(r.weapons.totalFired)) wTot[wn] = (wTot[wn] ?? 0) + f;
    for (const [wn, p] of Object.entries(r.weapons.peak1s)) wP1[wn] = Math.max(wP1[wn] ?? 0, p);
    for (const [wn, p] of Object.entries(r.weapons.peak5s)) wP5[wn] = Math.max(wP5[wn] ?? 0, p);
  }
  const wRows = Object.keys(wSec).map(wn => ({
    wn, kind: d.weapon[wn]?.Kind ?? '?', ready: !!d.weapon[wn]?.Ready,
    sec: wSec[wn], avg: wTot[wn] / Math.max(1, wSec[wn]),
    p5: (wP5[wn] ?? 0) / 5, p1: wP1[wn] ?? 0,
  })).sort((a, b) => b.avg - a.avg);
  for (const r of wRows) {
    console.log(`  ${r.wn.padEnd(20)} ${r.kind.padEnd(6)} ${r.ready ? 'Ready' : 'Plan '}  avg ${r.avg.toFixed(2).padStart(5)}/s  peak5s ${r.p5.toFixed(2).padStart(5)}/s  peak1s ${String(r.p1).padStart(2)}/s  (${r.sec} car-s)`);
  }

  // Endless wave peaks by map
  console.log('\n=== ENDLESS REACH & PEAKS BY MAP (W16+) ===');
  for (const map of maps) {
    for (const diff of diffs) {
      const sub = endlessRuns.filter(r => r.meta.map === map && r.meta.difficulty === diff && r.endless.secTotal > 0);
      if (!sub.length) { console.log(`  ${map} ${diff}: 0 reached endless`); continue; }
      const waves = sub.map(r => r.wave), alive = sub.map(r => r.endless.alive), tw = sub.map(r => r.endless.towers), mg = sub.map(r => r.endless.merged), c15 = sub.map(r => r.endless.cluster15);
      console.log(`  ${map.padEnd(8)} ${diff.padEnd(6)} n=${String(sub.length).padStart(2)}  wave med ${pct(waves, 0.5)} max ${Math.max(...waves)}  alive med ${pct(alive, 0.5)} max ${Math.max(...alive)}  cl15 max ${Math.max(...c15)}  towers med ${pct(tw, 0.5)} max ${Math.max(...tw)}  merged max ${Math.max(...mg)}`);
    }
  }

  const outPath = process.argv[2];
  if (outPath) fs.writeFileSync(outPath, JSON.stringify({ elapsedSec: (Date.now() - t0) / 1000, count: out.length, runs: out }, null, 0));
  console.log(`\nDone: ${jobs.length} rounds in ${((Date.now() - t0) / 1000).toFixed(1)} s (${workers} workers).`);
}
