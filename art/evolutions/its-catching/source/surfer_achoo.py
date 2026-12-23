# What It's Catching does to a surfer: python run.py surfer_achoo.py -> surfer-achoo.blend and .glb
ATLAS = 'Germ'; import os; D_ = os.path.dirname(os.path.abspath(__file__)); exec(open(D_ + '/../../strike/source/kit.py', encoding='utf8').read().replace("os.path.dirname(os.path.abspath(__file__))", "os.path.dirname(os.path.abspath(D_ + '/../../strike/source/kit.py'))", 1))
def mix(a, b, u): return tuple(mix(x, y, u) for x, y in zip(a, b)) if isinstance(a, (tuple, list)) else a + (b - a) * u
STAND = dict(body=(2, 0, 0), at=(0, 0, 0), spine=(2, 0, 0), chest=(2, 0, 0), head=(-2, 0, 0), ua=((-.42, -.12, -.90), (.42, -.12, -.90)), fa=((-.24, -.42, -.88), (.24, -.42, -.88)), th=((-.12, -.10, -.98), (.12, -.10, -.98)), ca=((-.08, .14, -.98), (.08, .14, -.98)), foot=((0, 0, -8), (0, 0, 8)))
AAH = dict(STAND, body=(-14, 0, 0), spine=(-10, 0, 0), chest=(-14, 0, 0), head=(-24, 0, 0), ua=((-.80, .20, .10), (.80, .20, .10)), fa=((-.30, -.72, .62), (.30, -.72, .62)), th=((-.12, -.24, -.96), (.12, -.24, -.96)), ca=((-.08, .06, -1), (.08, .06, -1)))
CHOO = dict(STAND, body=(34, 0, 0), spine=(14, 0, 0), chest=(20, 0, 0), head=(16, 0, 0), ua=((-.62, .74, .26), (.62, .74, .26)), fa=((-.50, .82, .20), (.50, .82, .20)), th=((-.22, .12, -.96), (.22, -.60, -.80)), ca=((-.12, .60, -.80), (.12, .28, -.95)), foot=((26, 0, -10), (0, 0, 10)))
def achoo(arm, f):      # aah... aaah... and on frame 17 a new germ is out. Then Surfer_Shiver or Surfer_Frozen
    t = f - 1; K = [(0, STAND), (6, {k: mix(STAND[k], AAH[k], .55) for k in STAND}), (8, {k: mix(STAND[k], AAH[k], .40) for k in STAND}), (14, AAH), (16, CHOO), (20, {k: mix(STAND[k], CHOO[k], .85) for k in STAND}), (30, STAND)]
    for (a, p), (c, q) in zip(K, K[1:]):
        if t <= c: u = smoothstep(a, c, t); break
    pose(arm, **{k: mix(p[k], q[k], u) for k in p})
surfer_file({'Surfer_Achoo': (31, achoo, lambda f: .10 * max(0, sin(pi * (f - 15) / 5)) if 15 < f < 20 else 0)}, 'surfer-achoo')
