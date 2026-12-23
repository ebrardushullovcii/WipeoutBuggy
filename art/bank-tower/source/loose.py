"""Loose pieces: the sack for the car, the coupon for other towers, the contract around an enemy, and the shark who walks. Runs inside build.py, last."""
start(); lathe(O, Z, [(0, .24), (.03, .34), (.16, .42), (.34, .40), (.50, .27), (.57, .15), (.63, .17), (.73, .26)], 'cream', 16, True); ring(Z * .575, Z, .155, .035, 'orange', 14, 6)
for v_, n in ((V((0, -.405, .27)), F), (V((0, .405, .27)), Y)): star(v_, .19, 'xp', (Z.cross(n), -n, Z), .16)
for i in range(4): a = tau * i / 4 + .4; star(V((.12 * cos(a), .12 * sin(a), .74)), .15, 'xplight' if i % 2 else 'xp', (polar(a), V((.2, -.5, .8)).normalized(), V((0, .85, .5))))
pipe([V((.14, -.05, .57)), V((.30, -.12, .52)), V((.36, -.16, .38))], [.03, .03, .015], 'orange', 5); done('X_Sack', None)
start(); lathe(O, Z, [(0, .42), (.06, .42), (.12, .12)], 'gold', 16); k_ = 40; pipe([V((.16 * cos(i * .9), .16 * sin(i * .9), .10 + 1.05 * i / k_)) for i in range(k_ + 1)], .035, 'steel', 5)
c = V((0, 0, 1.85)); w = [(-1.35, -.68), (1.35, -.68)] + [(1.35 - .12 * (i % 2), -.68 + 1.36 * i / 8) for i in range(1, 8)] + [(1.35, .68), (-1.35, .68)] + [(-1.35 + .12 * (i % 2), .68 - 1.36 * i / 8) for i in range(1, 8)]; slab(c, X, Z, F, w, .12, 'orange', .02)
for d in (F, Y): sticker(c + d * .068, d, 2.36, 1.20, 'coupon')
done('X_Coupon', None)
start(); n = 34; pts = [V(((.50 + .03 * sin(i * 2.2)) * cos(i * .56), (.44 + .03 * sin(i * 2.2)) * sin(i * .56), .55 + .92 * i / n)) for i in range(n + 1)]   # around a surfer, from the knees to the chest
for sg in (1, -1):
    b = here()
    for i, p in enumerate(pts): d = V((p.x, p.y, 0)).normalized(); G.vs += [p + d * .012 * sg - Z * .15, p + d * .012 * sg + Z * .15]
    for i in range(n): q = [b + 2 * i, b + 2 * i + 2, b + 2 * i + 3, b + 2 * i + 1]; t0, t1 = fold(i / n * 3 + 1e-6), fold((i + 1) / n * 3 - 1e-6); uv = [(0, t0), (0, t1), (1, t1), (1, t0)]; face(q if sg > 0 else q[::-1], 'contract' if sg > 0 else 'paper', uv if sg > 0 else uv[::-1])
lathe(V((0, -.50, 1.05)), F, [(0, .19), (.05, .19), (.07, .15)], 'red', 14); star(V((0, -.585, 1.05)), .10, 'gold', fat=.2)
done('X_Contract', None)
SPOTS['walk'] = dict(lean=4, head=(0, 0, 0), jaw=6, lids=30); shark('X', None, Matrix(), shark_pose(**SPOTS['walk']))
