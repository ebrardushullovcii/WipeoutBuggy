"""Black Run in metres: the driving line, heights, jumps, shortcuts, widths and the fading gravity. Same function names as race-canyon/source/route.py,
so the game's race export reads it too. u is metres to the right of the middle line. Needs only numpy: the export runs this inside Blender."""
import numpy as np
from math import *
START = 57.5                                                            # the ski valley's gate looks this way, so neither map has to be turned
# radius and turn, or length and 0. Turns to the left are positive. Each shortcut is the straight line across a left-right-left bend.
course = [(85, 0), (50, 62), (58, -124), (50, 62), (125, 0), (70, -60), (225, 0), (50, 270), (100, 0), (56, -66), (60, 132), (56, -66), (204, 0), (630, 52.5), (30, 0)]
def ease(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)
def window(a, b, x, f=8): return ease(a - f, a, x) * ease(b + f, b, x)
X0 = Y0 = L = 0
A0 = radians(START)
segs = []
for r, d in course:
    length = abs(r * radians(d)) if d else r
    k = radians(d) / length
    segs.append((L, X0, Y0, A0, k))
    if d:
        X0 += (sin(A0 + radians(d)) - sin(A0)) / k
        Y0 += (cos(A0) - cos(A0 + radians(d))) / k
    else: X0 += r * cos(A0); Y0 += r * sin(A0)
    A0 += radians(d); L += length
segs = np.array(segs)
def line(a):
    i = np.maximum(0, np.searchsorted(segs[:, 0], a, side='right') - 1)
    d, x, y, h, k = segs.T[:, i]
    u = a - d; t = h + k * u; den = np.where(k == 0, 1, k)
    return x + np.where(k == 0, np.cos(h) * u, (np.sin(t) - np.sin(h)) / den), y + np.where(k == 0, np.sin(h) * u, (np.cos(h) - np.cos(t)) / den), t
at = lambda i: float(segs[i, 0])                                        # station where a piece of the course begins
cuts = [(at(1), at(4)), (at(9), at(12))]
cut_names = ['Chalet Roofs', 'Bob Run']
J = [at(4) + 46, at(6) + 34, at(12) + 90]                               # the three lips
KICK = 20.
# floor before the kick, slope at the lip, open gap | first drop below the lip, landing slope, how long that slope lasts, end of the landing
_f = [(108., .32, 18.), (96., .26, 24.), (39.4, .34, 23.)]
fall = [(2.2, .17, 24., 62.), (1.6, .25, 52., 102.), (2.2, .31, 64., 114.)]
jumps = [(p, g, m, g + m * KICK / 2 - (d + s * a + s * (b - a) / 2), gap) for p, (g, m, gap), (d, s, a, b) in zip(J, _f, fall)]
# ---- The last 600 m: up. Hops that get longer as gravity fades. Every metre of the road goes up, also behind a hop
UP = J[2] + fall[2][3]                                                  # here the climb begins
RISE = 78.
HOPS = [(66., .24), (72., .27), (82., .30), (94., .33), (108., .36), (122., .38)]      # length of each hop, and how sharp its edge is
RAMP = .3                                                               # share of a hop that is ramp
FINISH = jumps[2][3] + RISE                                             # height of the finish
FADE = (J[2] + 30., L - 110., .4)                                       # gravity in the air is whole before the first station and 0.4 of it from the second on, like on the moon
def gravity(a): return 1 - (1 - FADE[2]) * np.clip((np.asarray(a, float) - FADE[0]) / (FADE[1] - FADE[0]), 0, 1)
lips = [UP + 14. + sum(q[0] for q in HOPS[:i]) + RAMP * h for i, (h, _) in enumerate(HOPS)]
def hop(a):
    """Added to the even climb: up along a ramp, a short round edge, and slowly back."""
    z = np.zeros(np.shape(a)); s = UP + 14.
    for h, k in HOPS:
        t = (a - s) / h; q = k * h * RAMP * (1 - RAMP); on = (t > 0) & (t < 1)
        up = np.clip(t / RAMP, 0, 1); z = np.where(on, np.where(t < RAMP, q * up ** 1.5, q * (1 - (t - RAMP) / (1 - RAMP))), z); s += h
    return z
# ---- Heights along the road: station, height and, where it matters, the slope there. A smooth line without waves of its own
S1, S2, S3 = (j[3] for j in jumps)
keys = [(-90, 134., 0), (4, 134., 0), (50, 127.6, -.19), (85, 122.6), (150, 119.5), (212, 117.4), (280, 113.4), (at(4), 110.8), (J[0] - KICK, 108., 0), (J[0] + 62, S1, 0),
        (J[0] + 78, S1 - .4), (J[1] - KICK, 96., 0), (J[1] + 102, S2, 0), (at(7) - 50, S2 - 1.6), (at(7) + 40, 70.5), (at(7) + 130, 64.), (at(8), 57.6), (at(8) + 50, 56.4), (at(9), 55.4),
        (at(9) + 75, 54.2), (at(9) + 134, 53.2), (at(9) + 200, 52.), (at(12), 51.2, -.06), (at(12) + 12, 49.6, -.24), (at(12) + 38, 41.4, -.26), (J[2] - KICK - 6, 39.4, 0), (J[2] - KICK, 39.4, 0), (UP, S3, 0),
        (UP + 24, S3 + 1.7, .141), (L - 44, FINISH - 2.6, .13), (L - 6, FINISH, 0), (L + 200, FINISH, 0)]
_d, _h = np.array([k[:2] for k in keys]).T; assert np.all(np.diff(_d) > 0), _d
_q = np.diff(_h) / np.diff(_d); _m = np.r_[0, [2 * a * b / (a + b) if a * b > 0 else 0. for a, b in zip(_q, _q[1:])], 0]
for i, k in enumerate(keys):
    if len(k) > 2: _m[i] = k[2]
# Crests to hop over between the jumps: station and height
crests = [(150, .8), (212, .9), (275, .8), (at(7) + 55, .7), (at(7) + 118, .7), (at(7) + 180, .7), (at(8) + 78, .8), (at(9) + 72, .8), (at(9) + 134, .9), (at(9) + 196, .8)]
CREST_L = 17.
bridges = [at(5) + 34, at(7) + 150, UP + 6.]                            # stations of the things you can drop: a gondola, a snow cannon, a satellite
def grade(a):
    a = np.asarray(a, float); i = np.clip(np.searchsorted(_d, a) - 1, 0, len(_d) - 2); w = _d[i + 1] - _d[i]; t = np.clip((a - _d[i]) / w, 0, 1)
    z = _h[i] * (1 + 2 * t) * (1 - t) ** 2 + _h[i + 1] * t * t * (3 - 2 * t) + w * (_m[i] * t * (1 - t) ** 2 - _m[i + 1] * t * t * (1 - t))
    for p, q in crests: z = z + q * np.clip(1 - np.abs(a - p) / CREST_L, 0, 1) ** 1.35
    z = z + hop(a)
    for (p, g, m, shelf, gap), (d, s, u1, run) in zip(jumps, fall):
        u = a - p
        z = np.where((u >= -KICK) & (u <= 0), g + m / (2 * KICK) * (KICK + u) ** 2, z)
        z = np.where((u > 0) & (u < run), g + m * KICK / 2 - d - s * u + s * np.maximum(u - u1, 0) ** 2 / (2 * (run - u1)), z)
    return z
# ---- The loop of ice: the road goes over a bridge, round, and through under it
def _cross():
    a = np.arange(at(6) + 60, at(7), .25); b = np.arange(at(8), at(9), .25); xa, ya, _ = line(a); xb, yb, _ = line(b); d = np.hypot(xa[:, None] - xb, ya[:, None] - yb); i, j = np.unravel_index(d.argmin(), d.shape); return float(a[i]), float(b[j])
over, under = _cross(); ARCH = 44.                                       # stations on top and below; half the length of the bridge
SKY = UP + 30.                                                          # from here on the road has no ground under it
EDGE = L - 14.                                                          # where it meets the moon
def racing(a):
    a = np.asarray(a, float)
    w = 10 + 1.6 * ease(.07, .36, abs(line(a + 10)[2] - line(a - 10)[2])) + 3.5 * window(UP, L - 40, a, 40)
    for p, *_ in jumps: w = np.maximum(w, 10 + 5 * window(p - 20, p, a, 24))
    return w
def width(a):
    w = racing(a)
    for (p, g, m, h, gap), (_, _, _, run) in zip(jumps, fall): w = np.maximum(w, 10 + 24 * window(p + gap + 3, min(p + run, over - ARCH - 8) if p < over else p + run, a, 28) * ease(p, p + gap, a))
    w = np.where(abs(a - over) < ARCH + 6, np.minimum(w, 16.), w)
    return w
def shoulder(a):
    a = np.asarray(a, float)
    w = 15. + 1.5 * window(-50, 41, a, 20) + 11 * window(UP, L + 80, a, 36)
    for c in cuts:
        for p in c: w = np.maximum(w, 15 + 3.5 * window(p - 14, p + 14, a, 22))
    for (p, g, m, h, gap), (_, _, _, run) in zip(jumps, fall):
        w = np.maximum(w, 15 + 5 * window(p - 20, p + 12, a, 24))
        w = np.maximum(w, 15 + 19 * window(p + gap + 3, p + run, a, 24))
    for i, last, more in ((0, 82, 20), (2, 114, 27)):                     # room for a car that lands far off line at full boost
        p, *_, gap = jumps[i]; w = np.maximum(w, 15 + more * window(p + gap + 14, p + last, a, 26))
    return w + (15.5 - w) * window(over - ARCH + 4, over + ARCH - 4, a, 14)
def cutlen(i):
    a, b = cuts[i]; return hypot(*(np.array(line(a)) - np.array(line(b)))[:2])
def shortcut_width(i, l):
    return 6.5 + 5.5 * ease(56, 20, np.minimum(l, cutlen(i) - l))
def bank(a):
    a = np.asarray(a, float)
    b = (line(a + 12)[2] - line(a - 12)[2]) * .235
    for entry, exit_ in cuts: b = b * ease(26, 49, abs(a - entry)) * ease(26, 49, abs(a - exit_))
    return b
def rim(a, u):
    """The bridge and the road through the sky have a soft raised edge, so nobody rolls off by accident."""
    a = np.asarray(a, float)
    return window(over - ARCH + 10, over + ARCH - 10, a, 12) * .2 * np.clip(np.abs(u) - 7.6, 0, 3.) ** 2 + window(SKY, EDGE - 20, a, 24) * .045 * np.clip(np.abs(u) - 16., 0, 8.5) ** 2
def surface(a, u):
    v = np.minimum(np.abs(u), 6.)
    crown = .095 * (v / 10.) ** 2 + .011 * np.maximum(np.abs(u) - 6, 0) * (1 - window(SKY, EDGE, np.asarray(a, float), 24))
    return grade(a) + u * bank(a) - crown + rim(a, u)
def ramp_z(i, a, u):
    p = jumps[i][0]
    return surface(a, u) - ease(20, 27, np.abs(u)) * .8 * (np.clip((a - p + 20) / 20, 0, 1) ** 2)
def cross(a, u=0):
    x, y, t = line(a)
    return x + np.sin(t) * u, y - np.cos(t) * u, surface(a, u)
# ---- Forks. Nothing of a shortcut hangs over the main road. On the road its floor runs DIP metres under it, out of sight. It comes up through the road's edge,
# is level with it at the kerb line, stays so for ROOM metres and has its own height RISE metres farther out. So a shortcut leaves and joins the road like a slip road.
# IN and OUT are how much later each shortcut's own shape begins and how much earlier it ends.
ROOM,RISE,DIP=2.,[8.,22.],.25
IN,OUT=[12.,0.],[24.,0.]
HOP=[0.,12.]   # how much nearer to the middle the two hops of Chalet Roofs are, so they stay clear of its ramps
def beside(i,l,u=0):
    """For a point of shortcut i: its station on the main road at the nearer fork, metres to the right of the middle line there, and metres beyond the kerb line (below 0: on the road)."""
    a,b=cuts[i];d=cutlen(i);l,u=np.broadcast_arrays(np.asarray(l,float),np.asarray(u,float));x0,y0,t0=line(a)
    x=x0+l*np.cos(t0)+u*np.sin(t0);y=y0+l*np.sin(t0)-u*np.cos(t0);far=l>d/2
    lo,hi=np.where(far,b-140.,a-40.),np.where(far,b+40.,a+140.);s=np.clip(np.where(far,b-(d-l),a+l),lo,hi)
    for _ in range(12):
        X,Y,T=line(s);s=np.clip(s+(x-X)*np.cos(T)+(y-Y)*np.sin(T),lo,hi)
    X,Y,T=line(s);v=(x-X)*np.sin(T)-(y-Y)*np.cos(T)
    return s,v,np.hypot(x-X,y-Y)-racing(s)
def own(i, l, u=0):
    """Height of a shortcut away from the forks: roofs with two hops, or a bob run with round sides."""
    a, b = cuts[i]; d = cutlen(i); l = np.asarray(l, float); s0, s1 = float(grade(a + .5) - grade(a - .5)), float(grade(b + .5) - grade(b - .5)); t = np.clip(l / d, 0, 1)
    z = grade(a) * (1 + 2 * t) * (1 - t) ** 2 + grade(b) * t * t * (3 - 2 * t) + d * (s0 * t * (1 - t) ** 2 - s1 * t * t * (1 - t)) + .018
    if i == 0:
        z = z + 3.6 * ease(16 + IN[0], 58 + IN[0], l) * ease(d - 16 - OUT[0], d - 58 - OUT[0], l)
        for p in (72. + HOP[0], 118. - HOP[1]): z = z + 1.1 * np.clip(1 - np.abs(l - p) / 15., 0, 1) ** 1.35
        return z + 0 * u
    return z + .11 * np.maximum(np.abs(u) - 3., 0) ** 2 * window(62, d - 62, l, 24)
def deck(i,l,u=0,sides=1.):
    """Height of a shortcut. At the forks it is level with the main road beside it, and hidden under it. sides=0: without a pipe's round sides, which is what the ground under it follows."""
    z=own(i,l,0*np.asarray(u,float));z=z+sides*(own(i,l,u)-z);s,v,c=beside(i,l,u);r=racing(s)+ROOM;road=surface(s,np.clip(v,-r,r))+.018   # beside the road the ground keeps the height of the road's edge
    return road-DIP*ease(1,-1,c)+(z-road)*ease(ROOM,ROOM+RISE[i],c)
def short(i, l, u=0):
    a, b = cuts[i]; x, y, t = line(a)
    return x + l * np.cos(t) + u * np.sin(t), y + l * np.sin(t) - u * np.cos(t), deck(i, l, u)
# Stretches of packed snow between the kicks and the gaps
sand = [(-60., J[0] - 20), (J[0] + jumps[0][4], J[1] - 20), (J[1] + jumps[1][4], J[2] - 20), (J[2] + jumps[2][4], L + 60)]
cut_solid = [(1.5, cutlen(i) - 1.5) for i in (0, 1)]                   # the shortcuts are drivable over their full width between these lengths
# ---- Where the neighbours' maps lie: add this to their coordinates to get race coordinates. Heights come from work/neighbours.npz
_t = radians(START); _gx, _gy, _ = line(-62.); SKI = (float(_gx) - 292 * cos(_t), float(_gy) - 292 * sin(_t))       # the ski valley's gate on top of its ski jump stands 62 m behind the start line
_gx, _gy, _ = line(L + 12.); MOON = (float(_gx) + 176., float(_gy) - 176.)                                      # where Black Run lands on the moon, 12 m past the finish
if __name__ == '__main__':
    print('finish', round(L, 1), 'heading', round(degrees(A0), 2), 'end', round(X0, 1), round(Y0, 1)); aa = np.linspace(0, L, 20000); xyz = np.array(cross(aa)); print('road', round(np.linalg.norm(np.diff(xyz, axis=1), axis=0).sum(), 1))
    for i, (a, b) in enumerate(cuts): print('cut', cut_names[i], round(a, 1), round(b, 1), 'length', round(cutlen(i), 1), 'saves', round(b - a - cutlen(i), 1))
    print('loop: over', over, 'under', under, 'height between them', round(float(grade(over) - grade(under)), 2)); print('jumps', [tuple(round(float(q), 2) for q in j) for j in jumps]); print('segments', [round(float(q), 1) for q in segs[:, 0]])
    print('climb from', round(UP, 1), 'to', round(L, 1), '| hops leave at', [round(p) for p in lips], '| hops end', round(UP + 14 + sum(q[0] for q in HOPS)), '| bridges', [round(b) for b in bridges], '| ski', SKI, 'moon', MOON)
    g = np.gradient(grade(aa), aa); ok = np.ones(len(aa), bool)
    for p, *_ in jumps: ok &= (aa < p - 21) | (aa > p + 20)
    k = np.where(ok, abs(g), 0); print('steepest', round(float(k.max()), 2), 'at', round(float(aa[k.argmax()])), '| before the climb', round(float(g[ok & (aa < UP)].max()), 3), 'is the steepest up, on it', round(float(g[(aa > UP + 2) & (aa < L - 14)].min()), 3), 'the flattest and', round(float(g[aa > UP].max()), 3), 'the steepest')
    s = np.arange(-24, L + 60, 2.); x, y, _ = line(s); d = np.hypot(x[:, None] - x, y[:, None] - y)
    far = abs(s[:, None] - s) > 110; far &= ~((abs(s[:, None] - over) < 75) & (abs(s - under) < 75)) & ~((abs(s[:, None] - under) < 75) & (abs(s - over) < 75))
    d[~far] = 999; q = [(round(float(d[i].min())), round(float(s[i])), round(float(s[d[i].argmin()]))) for i in range(0, len(s), 12) if d[i].min() < 85]; print('close', q)
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f, (p, r) = plt.subplots(2, 1, figsize=(12, 15), gridspec_kw=dict(height_ratios=[3, 1])); p.plot(x, y, lw=8, c='#b0b8c0'); p.set_aspect('equal')
    for i in (0, 1): l = np.arange(0, cutlen(i), 4.); p.plot(*short(i, l)[:2], c='teal', lw=4)
    for v in range(0, int(L), 100): a, b, _ = line(v); p.text(float(a), float(b), '%d/%d' % (v, grade(v)))
    for v, c in [(j[0], 'red') for j in jumps] + [(b, 'purple') for b in bridges]: a, b, _ = line(v); p.plot(a, b, 'o', c=c)
    t = np.linspace(0, 2 * pi, 90); p.plot(MOON[0] + 294 * np.cos(t), MOON[1] + 249 * np.sin(t), c='orange'); p.plot(SKI[0] + 300 * np.cos(t), SKI[1] + 255 * np.sin(t), c='steelblue'); r.plot(s, grade(s)); r.grid(); f.savefig('work/route.png', dpi=60)
