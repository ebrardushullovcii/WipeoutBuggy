// Checks game/CornLanes.h against the simulator's lanes.mjs on the real ground: the same drives must give the same ways.
// The rounds were simulated with a quicker, rounded version of the same rule, so this also counts where that one chooses differently.
//   g++ -std=c++17 -O2 -o work/test-lanes game/test-lanes.cpp && node game/test-lanes.mjs
import fs from 'node:fs'; import zlib from 'node:zlib'; import {execFileSync} from 'node:child_process'; import {Lanes} from '../sim/lanes.mjs';
const b = zlib.gunzipSync(fs.readFileSync('data/ground-corn.bin.gz')), [w, h, , x0, y0] = [8, 12, 16, 20, 24].map(i => b.readInt32LE(i)), n = w*h; fs.mkdirSync('work', {recursive: true}); fs.writeFileSync('work/ground.bin', b);
const f = {w, h, x0: x0/100, y0: y0/100, z: Float32Array.from({length: n}, (_, i) => b.readInt16LE(32 + 2*i)/100), tank: Uint16Array.from({length: n}, (_, i) => b.readUInt16LE(40 + 3*n + 2*i))};
let seed = 5; const rand = () => (seed = seed*16807 % 2147483647)/2147483647; let bad = 0;
for (const many of [0, 1, 6, 40]) {
  const L = new Lanes(f, {least: .01}), usual = new Lanes(f), drives = []; for (let k = 0; k < many; k++) { let x = rand()*500 - 250, y = rand()*420 - 210, a = rand()*6.28; for (let i = 0; i < 30; i++) { const p = x + Math.cos(a)*5, q = y + Math.sin(a)*5; drives.push([x, y, p, q]); x = p; y = q; a += rand()*.6 - .3; } }
  for (const d of drives) { L.drive(...d); usual.drive(...d); } L.update(1); usual.update(1); const out = execFileSync('work/test-lanes', ['work/ground.bin'], {input: drives.map(d => d.join(' ')).join('\n'), maxBuffer: 1e8, stdio: ['pipe', 'pipe', 'inherit']}).toString().trim().split('\n').map(l => l.split(' ').map(Number));
  let most = 0, other = 0; out.forEach(([d, v], i) => { const D = L.direct[i]/10, V = L.way ? L.way[i]/10 : 1e9; if ((d >= 1e8) !== (D >= 1e7)) other++; else if (d < 1e8) { most = Math.max(most, Math.abs(d - D)); if (L.way) most = Math.max(most, Math.abs(v - V)); } });
  let differ = 0, all = 0; if (usual.way) out.forEach(([d, v], i) => { if (d >= 1e8 || d < 20) return; all++; const x = f.x0 + (i % L.w + .5)*3, y = f.y0 + (Math.floor(i/L.w) + .5)*3; differ += (v < 3.5*d*.9) !== usual.wants(x, y, false); });
  const ok = most < .5 && !other && differ <= all*.01; bad += !ok; console.log(`${ok ? '  ok ' : ' BAD '} ${many} drives: biggest difference ${most.toFixed(2)} m on ways of up to ${Math.max(...out.map(q => q[1] < 1e8 ? q[1] : 0)).toFixed(0)} m, reached differently: ${other}, other choice than in the simulated rounds: ${differ} of ${all} places`);
}
process.exit(bad ? 1 : 0);
