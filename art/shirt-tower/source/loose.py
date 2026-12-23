"""Pieces that no tier shows by itself. Runs inside build.py."""
start(); roll(O, X, .40, 1.2, dye, blue, 18); link('X_Shirt_Roll', finish('X_Shirt_Roll', MATS), None, shift(12, 0, 0))
start(); pipe([V((0, .2, .05)), V((0, -.25, 0)), V((.02, -.7, -.12)), V((.03, -1.0, -.5)), V((.03, -1.08, -.95))], [.30, .36, .37, .34, .16], tongue, 12, flat=.38)
link('TT_Tongue', finish('TT_Tongue', MATS), 'TT_Jaw', shift(H + V((0, -1.15, -1.42))))
start(); slab(Z * .16, X, Y, Z, rect(1.5, 1.3, .14, 3), .30, dye, .12, True); slab(Z * .36, X, Y, Z, rect(1.3, .55, .12, 3), .14, dye, .05, True)
link('TT_Folded', finish('TT_Folded', MATS), 'TT_Body', shift(tp(0, 9.1, .25)) @ turn(90, 'X'))
# the tail, unrolled like a party blower: over the edge of the counter and along the ground. The pivot is where his hips lie
FP0 = V((-3.3, 0, CT + 1.45)); pf = spline([FP0, V((-4.5, -.02, 3.62)), V((-5.25, -.06, 2.5)), V((-5.7, -.15, 1.35)), V((-6.5, -.35, .66)), V((-7.5, -.55, .50)), V((-8.4, -.45, .47))], 6); nf = len(pf) - 1
start(); rf_ = [lerp(1.12, .36, (i / nf) ** .75) for i in range(nf + 1)]; loft(pf, rf_, 18, skin, 0, 1, .05, 3, lambda i: V((1, 0, 0)) if i < nf * .6 else Z, vper=20)
for a, b, off in ((13, 21, .08), (26, nf, .06)):
    rr = [r + off for r in rf_[a:b + 1]]; rows = [[p + (u * cos(tau * j / 20) + v * sin(tau * j / 20)) * r for j in range(20)] for (u, v, w), p, r in zip(tubeframes(pf[a:b + 1]), pf[a:b + 1], rr)]
    join(rows, TN['sock'], 20, True, False, vrep=2); ring(pf[a], (pf[a + 1] - pf[a]).normalized(), rf_[a] + off + .02, .11, orange, 20, 6)
d = (pf[-1] - pf[-2]).normalized(); shoe(pf[-1] + d * .42, -d, (-.1, -.25, 1))
done('TT_Tail_Flat', 'TT_Ground', FP0)
