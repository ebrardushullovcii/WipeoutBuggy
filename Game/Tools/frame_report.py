"""Summarises an Unreal CSV profile: python frame_report.py <file.csv>. Leaves out loading and the first two seconds."""
import csv, sys
csv.field_size_limit(10 ** 8)
rows = list(csv.reader(open(sys.argv[1], encoding='utf8', errors='replace')))
head = max((r for r in rows if 'FrameTime' in r), key=len)
ix = {n: i for i, n in enumerate(head)}


def col(name):
    out, t = [], 0
    if name not in ix: return out
    for r in rows:
        try: f, v = float(r[ix['FrameTime']]), float(r[ix[name]])
        except (ValueError, IndexError): continue
        if f > 1000: t = 0; out = []; continue
        t += f
        if t > 2000: out.append(v)
    return out


f = col('FrameTime')
s = sorted(f); pick = lambda q: s[min(int(len(s) * q), len(s) - 1)]
print(f'{len(f)} frames, {sum(f) / 1000:.0f} s: average {1000 * len(f) / sum(f):.0f} fps, median {1000 / pick(.5):.0f}, slowest 1% {1000 / pick(.99):.0f}, worst frame {s[-1]:.0f} ms, over 33 ms: {sum(x > 33.4 for x in f)}')
for n in ('GameThreadTime', 'RenderThreadTime', 'GPUTime', 'RHIThreadTime'):
    c = sorted(col(n))
    if c: print(f'  {n}: typical {c[len(c) // 2]:.1f} ms, slowest 1% {c[int(len(c) * .99)]:.1f} ms')
g = {n: col(n) for n in ix if n.startswith('GPU/') and n != 'GPU/Total'}
for n, c in sorted(g.items(), key=lambda k: -(sum(k[1]) / max(len(k[1]), 1)))[:9]:
    if c: print(f'    {n}: {sum(c) / len(c):.2f} ms')
