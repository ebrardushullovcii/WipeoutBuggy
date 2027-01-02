"""Mixes what a tape of the harness says with the game's own sounds, so that it can be heard and measured without Unreal:
python3 sound_mix.py <tape> [out.wav]. Needs numpy and scipy. play tidetape writes such a tape, see TideSoundTests.cpp.
It says how loud everything is together, how often each sound comes, and how far each one stands above whatever else is heard in its loudest 0.4 seconds.
play triptape writes one of a Road Trip, see TripMixTests.cpp. There, sounds from a place are as far away as they were for the camera. In Tower Defense they aren't, and islands' own events are missing."""
import csv, pathlib, re, sys, wave
from collections import defaultdict
import numpy as np
from scipy.signal import lfilter
RATE = 48000; root = pathlib.Path(__file__).resolve().parents[1] / 'art/sound'
TABLE = {r['Name']: r for r in csv.DictReader(open(root / 'sounds.csv', encoding='utf8'))}
def family(f): return f if f in TABLE else re.sub(r'_\d\d$', '', f)
_files = {}
def load(f):
    """One file as mono. A song that isn't in Git is replaced by the older one it took over from, at the new one's loudness."""
    if f in _files: return _files[f]
    row = TABLE.get(family(f)); p = None; gain = 1.
    if row:
        p = root / row['Folder'] / (f + '.wav')
        if not p.exists():
            old = f.replace('_new', ''); old = old if (root / 'music' / (old + '.wav')).exists() else re.sub(r'music_[a-z]+(_b)?_(\d)', r'music_battle_\2', old)
            p = root / 'music' / (old + '.wav')
            gain = 10 ** ((float(row['Lufs']) - float(TABLE[old]['Lufs'])) / 20) if old in TABLE and p.exists() else 1.
    if not p or not p.exists(): print('no file for', f); _files[f] = np.zeros(1); return _files[f]
    w = wave.open(str(p)); a = np.frombuffer(w.readframes(w.getnframes()), np.int16 if w.getsampwidth() == 2 else np.uint8).astype(np.float32) / 32768
    _files[f] = a.reshape(-1, w.getnchannels()).mean(1) * gain; return _files[f]
def weigh(x):
    """The ear's weighting from ITU-R BS.1770, at 48 kHz."""
    x = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x)
    return lfilter([1., -2., 1.], [1, -1.99004745483398, .99007225036621], x)
def loud(p): return -.691 + 10 * np.log10(np.maximum(p, 1e-12))  # one channel, as the numbers in sounds.csv
def whole(x):
    k = weigh(x); n, hop = int(.4 * RATE), int(.1 * RATE); c = np.concatenate([[0], np.cumsum(k.astype(np.float64) ** 2)]); i = np.arange(0, max(len(x) - n, 1), hop)
    p = (c[np.minimum(i + n, len(x))] - c[i]) / n; l = loud(p); g = p[l > -70]
    if not len(g): return -99, l
    g = g[loud(g) > loud(g.mean()) - 10]; return float(loud(g.mean())), l
def limit(x, top=-2.):
    """Fast, as the one at the end of the game."""
    t = 10 ** (top / 20); need = np.minimum(1, t / np.maximum(np.abs(x), 1e-9)); step = 48; n = len(x) // step + 1
    low = np.minimum.reduceat(need, np.arange(0, len(x), step)); g = np.empty(len(low)); now = 1.; up = np.exp(-step / RATE / .1)
    for i, v in enumerate(low): now = min(v, 1 - (1 - now) * up); g[i] = now
    return x * np.repeat(g, step)[:len(x)], g
def main(tape, out=None):
    notes, beds, parts = [], [], []
    for line in open(tape):
        w = line.split()
        if w[0] == 'N': notes.append((float(w[1]), w[2], float(w[3]), float(w[4])))
        elif w[0] == 'B': beds.append((float(w[1]), {k: float(v) for k, v in (x.split('=') for x in w[2:])}))
        elif w[0] == 'M': parts = w[1:]
    end = max(beds[-1][0], notes[-1][0]) + 3; size = int(end * RATE); t = np.arange(size) / RATE; at = np.array([b[0] for b in beds])
    groups = defaultdict(lambda: np.zeros(size, np.float32)); single = []
    for key in sorted({k for _, b in beds for k in b} | ({'beach_loop'} if parts else set())):
        level = np.array([b.get(key, .35 if key == 'beach_loop' else 0) for _, b in beds])
        if level.max() <= 0: continue
        a = load(parts[int(key[4:])] if key.startswith('part') else key)
        groups['music' if key.startswith(('part', 'music')) else 'loops'] += np.resize(a, size) * np.interp(t, at, level).astype(np.float32)
    playing = defaultdict(list); skipped = 0
    for when, f, vol, pitch in notes:
        a = load(f); row = TABLE.get(family(f), {}); now = playing[family(f)] = [x for x in playing[family(f)] if x > when]
        if len(now) >= int(row.get('MaxAtOnce') or 3) and row.get('HighPriority') != 'True': skipped += 1; continue  # the game doesn't play more of one sound at once
        now.append(when + len(a) / RATE / pitch); a = np.interp(np.arange(0, len(a), pitch), np.arange(len(a)), a).astype(np.float32) * vol; i = int(when * RATE); a = a[:size - i]
        groups['sounds'][i:i + len(a)] += a; single.append((when, f, i, a))
    mix = sum(groups.values()); kmix = weigh(mix); n = int(.4 * RATE); stands = defaultdict(list); last = {}; same = defaultdict(int); gaps = defaultdict(list)
    for when, f, i, a in single:
        fam = family(f); k = weigh(np.pad(a, (0, max(0, n - len(a))))); c = np.concatenate([[0], np.cumsum(k.astype(np.float64) ** 2)]); j = int(np.argmax(c[n:] - c[:-n])); seg = k[j:j + n]; rest = kmix[i + j:i + j + n]
        m = min(len(rest), n); stands[fam].append((loud(np.mean(seg ** 2)), loud(np.mean((rest[:m] - seg[:m]) ** 2))))
        if fam in last: gaps[fam].append(when - last[fam][0]); same[fam] += last[fam][1] == f and int(TABLE.get(fam, {}).get('Versions', 1)) > 1
        last[fam] = (when, f)
    done, g = limit(mix); total, l = whole(done)
    print(f'{end - 3:.0f} s. Together {total:.1f} LUFS, loudest 0.4 s {l.max():.1f}. The limiter works {100 * np.mean(g < .98):.1f}% of the time, at most {20 * np.log10(g.min()):.1f} dB.')
    for k, x in sorted(groups.items()): print(f'  {k:8} {whole(x)[0]:6.1f} LUFS')
    per = np.bincount([int(s[0]) for s in single]); print(f'  sounds a second: {per.mean():.1f}, in the busiest one {per.max()}. {skipped} more had no voice left')
    print(f'{"sound":28}{"times":>6}{"a minute":>9}{"LUFS":>7}{"above the rest":>15}{"worst":>7}{"same again":>11}')
    for fam, v in sorted(stands.items(), key=lambda p: -len(p[1])):
        v = np.array(v); d = v[:, 0] - v[:, 1]; print(f'{fam:28}{len(v):6}{len(v) * 60 / (end - 3):9.1f}{np.median(v[:, 0]):7.1f}{np.median(d):15.1f}{d.min():7.1f}{same[fam]:11}')
    if out:
        w = wave.open(out, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes((np.clip(done, -1, 1) * 32767).astype(np.int16).tobytes()); w.close()
if __name__ == '__main__': main(*sys.argv[1:])
