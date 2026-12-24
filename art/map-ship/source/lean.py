"""The ship leans: when, how far, and what that does to the car, the crowd and loose things. Gravity turns, the ground stays as it is.

  python source/lean.py            writes ../lean.json for the game and prints what the lean does

car():   the coast's test car (roam.py) with gravity that leans.   slide():   a lounger, a beach ball or a stunned surfer on the deck."""
import sys, json; import numpy as np, numba; from numba import njit; from math import *
from pathlib import Path
HERE = Path(__file__).resolve().parent; WORK = HERE / '..' / 'work'; COAST = HERE / '..' / '..' / 'map-coast' / 'source'
# Degrees, seconds between two leans, seconds to get there (and back), seconds it stays. It takes turns: port, starboard, port
LEAN = dict(degrees=6., every=45., over=12., stay=8., event_degrees=12.)
CROWD = .25                                                             # how much faster people walk downhill at the full 6 degrees, and slower uphill
BOUNCE, HOP = .7, 1.5                                                    # the rail round the deck: share of the speed into it that comes back, and metres per second up.
GRIP = .35                                                              # share of the sideways pull a car feels while its tyres hold. In the air it feels all of it
CYCLE = np.array([radians(LEAN['degrees']), LEAN['every'], LEAN['over'], LEAN['stay'], GRIP])
@njit(cache=True)
def angle(t, c):
    """How far the ship leans at second t, in radians. Above zero port (+Y) is the low side. One lean is over + stay + over long."""
    n = int(t // c[1]); u = t - n * c[1]
    k = u / c[2] if u < c[2] else 1. if u < c[2] + c[3] else 1 - (u - c[2] - c[3]) / c[2] if u < 2 * c[2] + c[3] else 0.
    k = k * k * (3 - 2 * k); return c[0] * k * (1 if n % 2 == 0 else -1)
# ---- The coast's car with four lines changed, so both always drive alike
def _car():
    s = (COAST / 'roam.py').read_text(encoding='utf8').replace('cache=True', 'cache=False')
    def swap(a, b):
        nonlocal s; assert s.count(a) == 1, (s.count(a), a); s = s.replace(a, b)
    swap("kink=.45,above=-99.):", "kink=.45,above=-99.,tilt=np.zeros(5),t0=0.):")
    swap(" for step in range(int(limit*60)):", " sy_=0.\n for step in range(int(limit*60)):\n  pull_=9.81*np.sin(angle(t0+step*dt,tilt)) if tilt[0]!=0 else 0.\n  if air:sy_+=pull_*dt\n  else:sy_=sy_*.9")          # sy_: sideways speed picked up in the air, gone soon after landing
    swap("  x+=c*v*dt;y+=s*v*dt;dist+=v*dt", "  if pull_!=0:\n   if air:y+=sy_*dt\n   else:\n    v=max(v+pull_*s*.4*dt,0.);l=pull_*c*tilt[4]/max(v,6.)*dt;cc=c*np.cos(l)-s*np.sin(l);s=c*np.sin(l)+s*np.cos(l);c=cc;y+=sy_*dt\n  x+=c*v*dt;y+=s*v*dt;dist+=v*dt")
    swap("def batch(T,N,ids,start,items,m,lo,G,S,speed,limit,soft=np.ones((1,1)),water=.02):", "def batch(T,N,ids,start,items,m,lo,G,S,speed,limit,soft=np.ones((1,1)),water=.02,tilt=np.zeros(5),t0=np.zeros(1)):")
    swap("tr,np.zeros((0,2)),13.,-1.,soft,water)", "tr,np.zeros((0,2)),13.,-1.,soft,water,.45,-99.,tilt,t0[i%len(t0)])")
    # The rail round the deck throws the car back instead of stopping it
    swap("   if keep<.5 or (v<4. and first<0):", "   if who==RAIL and v>2.:\n    vx_=v*(c-(1+BOUNCE)*into*nx);vy_=v*(s-(1+BOUNCE)*into*ny);v=hypot(vx_,vy_);c=vx_/v;s=vy_/v;bumps+=1;x+=nx*.1;y+=ny*.1\n    if not air:vz=HOP;z+=.02;air=True;x0,y0=x,y\n    continue\n   if keep<.5 or (v<4. and first<0):")
    import types; m = types.ModuleType('roam_lean'); m.__file__ = str(COAST / 'roam.py'); m.angle = angle; m.BOUNCE, m.HOP = BOUNCE, HOP; f = WORK / 'collision.npz'; n = [str(q) for q in np.load(f)['names']] if f.exists() else []; m.RAIL = n.index('Ship rail') if 'Ship rail' in n else -5; exec(compile(s, 'roam.py with a lean', 'exec'), m.__dict__); return m
roam = _car()
def batch(w, S, v, limit, how=None):
    """Like roam.batch. With a lean, every drive starts at its own moment of the cycle."""
    return roam.batch(*roam.args(w), S, v, limit, w['soft'], w['water'], np.zeros(5) if how is None else how, np.random.default_rng(9).uniform(0, 2 * LEAN['every'], len(S)))
# ---- Loose things: they slide where the leaning gravity and the ground send them, and drag slows them
@njit(cache=True)
def _slide(H, x0, y0, P, tilt, t0, limit, drag, air, every):
    """P: x, y per thing. Returns their places every few steps. H: height per metre. drag: share of its weight that rubs. air: loss per second."""
    dt = 1 / 30.; n = int(limit * 30); out = np.zeros((n // every + 1, len(P), 2)); q = P.copy(); v = np.zeros(P.shape); ny, nx = H.shape
    for k in range(n + 1):
        if k % every == 0: out[k // every] = q
        a = angle(t0 + k * dt, tilt)
        for i in range(len(P)):
            u = min(max(q[i, 0] - x0, 1.), nx - 3.); w = min(max(q[i, 1] - y0, 1.), ny - 3.); c = int(u); r = int(w)
            gx = .5 * (H[r, c + 1] - H[r, c - 1]); gy = .5 * (H[r + 1, c] - H[r - 1, c]); fx = -9.81 * gx; fy = -9.81 * gy + 9.81 * np.sin(a); s = np.hypot(v[i, 0], v[i, 1])
            if s < .05 and np.hypot(fx, fy) < drag * 9.81: v[i] = 0.; continue
            rub = drag * 9.81 / max(s, .3); v[i, 0] += (fx - v[i, 0] * (rub + air)) * dt; v[i, 1] += (fy - v[i, 1] * (rub + air)) * dt; q[i] += v[i] * dt
    return out
def slide(H, x0, y0, P, degrees_=None, t0=0., limit=45., drag=.03, air=.1, every=15):
    how = CYCLE.copy(); how[0] = radians(LEAN['degrees'] if degrees_ is None else degrees_); return _slide(H.astype(float), float(x0), float(y0), np.asarray(P, float), how, t0, limit, drag, air, every)
def table():
    """What the game needs, with what each line means."""
    import design as d
    return dict(note='The deck leans by turning gravity, the sea and the sky. The ground, the towers and the walking grid never move. Positive leans make port, map +Y, the low side.', lean_degrees=LEAN['degrees'], every_seconds=LEAN['every'], seconds_to_get_there=LEAN['over'], seconds_it_stays=LEAN['stay'],
        first_side=1, eases='k * k * (3 - 2 * k) on the way there and back', crowd_faster_downhill=CROWD, car_grip_share=GRIP, event=dict(wave=10, lean_degrees=LEAN['event_degrees']), net=dict(throws_you_metres=40, up_metres=9, inside_from_edge_metres=[3, 22]),
        rail=dict(height_metres=d.RAIL, metres_from_edge=d.RAIL_AT, throws_back_share=BOUNCE, up_metres_per_second=HOP, open_at_x_y_half_width=d.gaps()))
if __name__ == '__main__':
    (HERE / '..' / 'lean.json').write_text(json.dumps(table(), indent=1) + '\n'); m = np.load(WORK / 'map.npz'); Z = m['z'].astype(float); D = m['d']; import design as d
    print('second  lean'); print('  '.join('%d: %.1f' % (t, degrees(angle(t, CYCLE))) for t in range(0, 100, 6)))
    print('sideways pull at %g degrees: %.2f m/s2, %.0f%% of gravity; at %g degrees %.0f%%' % (LEAN['degrees'], 9.81 * sin(CYCLE[0]), 100 * sin(CYCLE[0]), LEAN['event_degrees'], 100 * sin(radians(LEAN['event_degrees']))))
    g = np.random.default_rng(2); P = np.c_[g.uniform(-200, 240, 3000), g.uniform(-135, 135, 3000)]; P = P[[D[int(round(y - d.Y0)), int(round(x - d.X0))] < -12 for x, y in P]]
    for name, drag, air in (('lounger', .05, .15), ('beach ball', .015, .5), ('stunned surfer', .09, .1)):
        q = slide(Z, d.X0, d.Y0, P, limit=90., drag=drag, air=air); r = slide(Z, d.X0, d.Y0, P, 1e-6, limit=90., drag=drag, air=air)
        side = (q[60] - r[60])[:, 1]; over = [np.mean([D[int(round(y - d.Y0)), int(round(x - d.X0))] > 0 for x, y in np.clip(k, (d.X0, d.Y0), (d.X1, d.Y1))]) for k in (q[60], q[-1])]
        print('%-14s after one lean: middle %.1f m to the low side, 1 in 10 more than %.0f m; in the net after one lean %.0f%%, after two %.0f%%' % (name, np.median(side), np.percentile(side, 90), 100 * over[0], 100 * over[1]))
