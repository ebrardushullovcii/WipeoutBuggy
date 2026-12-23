"""Mixes the race's real sounds and music under a film: python race_mix.py film.csv engine.wav out.wav <art/sound>

The game writes the CSV while it films: which sound starts when, and how loud and high every loop is."""
import csv, os, sys, wave
import numpy as np
RATE = 48000
cues, engine, out, art = sys.argv[1:5]


def load(name):
    for d in ('effects', 'music'):
        p = os.path.join(art, d, name + '.wav')
        if os.path.exists(p):
            with wave.open(p) as w: x = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768; return x.reshape(-1, w.getnchannels())
    print('no file for', name); return None


files = {}
def sound(name):
    if name not in files: files[name] = load(name)
    return files[name]


with wave.open(engine) as w: motor = np.frombuffer(w.readframes(w.getnframes()), '<i2').astype(np.float32) / 32768
n = len(motor); mix = np.repeat(motor[:, None] * .4, 2, 1)
rows = list(csv.DictReader(open(cues, encoding='utf8')))
sides = lambda pan: np.array([np.sqrt((1 - pan * .8) / 2), np.sqrt((1 + pan * .8) / 2)], np.float32) * np.sqrt(2)
for r in rows:
    if r['kind'] != 'once': continue
    x = sound(r['file'])
    if x is None: continue
    p = float(r['pitch']); a = int(float(r['time']) * RATE); k = np.arange(0, len(x) - 1, p)
    y = x[k.astype(int)] * float(r['volume']) * (sides(float(r['pan'])) if x.shape[1] == 1 else 1)
    if a < n: y = y[:n - a]; mix[a:a + len(y)] += y
loops = {}
for r in rows:
    if r['kind'] == 'loop': loops.setdefault(r['file'], []).append([float(r[k]) for k in ('time', 'volume', 'pitch', 'pan')])
for name, v in loops.items():
    x = sound(name.split('#')[0])
    if x is None: continue
    v = np.array(v); t = np.arange(n) / RATE
    gaps = np.r_[True, np.diff(v[:, 0]) > .12]  # silent in between
    loud = np.interp(t, v[:, 0], v[:, 1], left=0, right=0)
    for i in np.flatnonzero(gaps)[1:]: loud[int(v[i - 1, 0] * RATE):int(v[i, 0] * RATE)] = 0
    at = np.cumsum(np.interp(t, v[:, 0], v[:, 2])); at -= at[int(v[0, 0] * RATE)]
    y = x[(at % (len(x) - 1)).astype(int)] * loud[:, None]
    if x.shape[1] == 1: pan = np.interp(t, v[:, 0], v[:, 3]); y = y * np.stack([np.sqrt(1 - pan * .8), np.sqrt(1 + pan * .8)], 1)
    mix[:] += y.astype(np.float32)
mix *= .8; peak = np.abs(mix); mix = np.where(peak > .8, np.sign(mix) * (.8 + .2 * np.tanh((peak - .8) / .2)), mix)
with wave.open(out, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE); w.writeframes((mix * 32000).astype('<i2').tobytes())
print('mixed', len(rows), 'cues,', len(loops), 'loops')
