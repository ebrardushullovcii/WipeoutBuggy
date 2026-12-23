"""The Wheel of Misfortune: a fairground wheel that enjoys cheating you. The car parks on the turntable in front of it."""
from base import *
C = V((0, 4.3, 5.0)); R = 3.55; N = 12


def wheel():
    f = Find('Wheel'); m = kit.Mesh()
    m.lathe((0, 0, 0), Z, [(-.5, 6.2), (.0, 6.2), (.28, 4.6), (.30, 4.5)], M('navy'), 48)
    m.lathe((0, 0, .27), Z, [(0, 4.42), (.05, 4.42)], M('red'), 48)
    for i in range(12): a = tau * i / 12; b = tau * (i + 1) / 12; m.sheet([[V((q * cos(t), q * sin(t), .335)) for t in np.linspace(a, b, 5)] for q in (4.3, 2.9, 1.5)][::-1], M(('cream', 'red')[i % 2]), .02)
    f.add('Platform', m); m = kit.Mesh(); bulbs(m, [(5.35 * cos(a), 5.35 * sin(a), .17) for a in np.arange(36) * tau / 36 if not (pi * .28 < a < pi * .72)], .085); f.add('Bulbs_Floor', m)
    # stand and booth
    m = kit.Mesh(); m.box((0, 5.4, .55), (3.0, .9, .6), M('teal'), .12)
    for s in (1, -1): m.tube([(s * 2.7, 5.5, .4), (s * .45, 5.1, 5.0)], (.24, .24), M('yellow'), 10); m.tube([(s * 3.6, 5.5, .2), (s * 3.95, 5.35, 5.2), (s * 3.2, 5.25, 8.5)], .17, M('red'), 10); m.ball((s * 3.6, 5.5, .2), .36, M('gold'), 12, 7)
    m.lathe((0, 4.75, 5.0), Y, [(-.2, .5), (.8, .5)], M('navy'), 20); m.tube([(3.95 * sin(t) , 5.3, 5.2 + 3.95 * cos(t)) for t in np.linspace(-pi * .58, pi * .58, 25)], (.2, .28), M('red'), 10); f.add('Stand', m)
    m = kit.Mesh(); bulbs(m, [(4.0 * sin(t), 4.98, 5.2 + 4.0 * cos(t)) for t in np.linspace(-pi * .55, pi * .55, 23)], .12); f.add('Bulbs_Arch', m)
    # the wheel itself
    m = kit.Mesh(); m.lathe(C, Y, [(.0, R + .02), (.26, R + .02), (.30, R - .2)], M('navy'), 48); m.lathe(C, Y, [(-.12, R + .22), (.24, R + .22), (.24, R - .02), (-.12, R - .02)], M('gold'), 48, closed=True)
    for i in range(N):
        a, b = tau * (i - .5) / N, tau * (i + .5) / N; good = i % 2 == 0; k = (('teal', 'green', 'yellow')[i // 2 % 3] if good else ('red', 'ink', 'orange')[i // 2 % 3])
        m.sheet([[C + V((q * sin(t), -.04, q * cos(t))) for t in np.linspace(a, b, 6)] for q in (.9, 2.2, R)], M(k), .04)
        p = C + V(((R - .12) * sin(b), -.14, (R - .12) * cos(b))); m.lathe(p + Y * .1, -Y, [(0, .07), (.26, .055)], M('chrome'), 8); m.ball(p - Y * .18, .085, M('chrome'), 8, 5)
        c = C + V((2.55 * sin(tau * i / N), -.08, 2.55 * cos(tau * i / N))); m.lathe(c, -Y, [(0, .50), (.05, .48)], M('cream'), 20); m.f.append
    f.add('Wheel', m, C)
    # the face in the middle does not turn with it
    c = C - Y * .15; face = solid('fa', [('+', ell(c, (1.02, .46, 1.02)), 0), ('+', ell(c + V((0, -.46, -.10)), (.22, .26, .19)), .05), ('+', ell(c + V((.55, -.26, -.18)), (.26, .2, .24)), .08), ('+', ell(c + V((-.55, -.26, -.18)), (.26, .2, .24)), .08), ('-', ell(c + V((.02, -.50, -.50)), (.56, .34, .20)), .04)], 4500, M('cream'), .05); m = kit.Mesh()
    for s in (1, -1): m.tube(curve([c + V(q) for q in ((0, -.66, -.27), (s * .30, -.62, -.24), (s * .62, -.50, -.20), (s * .86, -.42, .04), (s * .74, -.44, .16))], 3), [.07, .10, .12, .125, .12, .11, .10, .085, .07, .05, .035, .02, .01], M('ink'), 9); eye(m, c + V((s * .34, -.32, .26)), .235, (s * .1, -1, -.10), 'green')
    m.sheet([[c + V((.54 * x, -.52 + .12 * x * x, z + .10 * x * x)) for x in np.linspace(-1, 1, 11)] for z in (-.40, -.53)], M('white'), .05)
    f.add('Face', [face, m], C)
    for s, n in ((1, 'L'), (-1, 'R')): m = kit.Mesh(); lid(m, c + V((s * .34, -.32, .26)), .235, M('cream'), .52, s * 14); f.add('Lid_' + n, m, c + V((s * .34, -.32, .26)), 'Face'); m = kit.Mesh(); m.tube([c + V((s * .12, -.60, .50)), c + V((s * .34, -.60, .62)), c + V((s * .62, -.42, .66))], [.05, .075, .03], M('ink'), 8, Z); f.add('Brow_' + n, m, c + V((s * .36, -.55, .58)), 'Face')
    m = kit.Mesh(); p = c + V((0, -.05, .86)); q = (ry(9)).to_4x4(); m.lathe((0, 0, 0), Z, [(0, .92), (.05, .95), (.10, .90)], M('ink'), 28); m.lathe((0, 0, .08), Z, [(0, .56), (.75, .64), (.80, .60)], M('ink'), 28); m.lathe((0, 0, .10), Z, [(0, .585), (.18, .60)], M('red'), 28); o = m.build('hat'); o.data.transform(Matrix.Translation(p) @ q); f.add('Hat', o, p, 'Face')
    # the pointer is his own white glove. It gives the wheel a little push when nobody looks
    m = kit.Mesh(); p = V((0, 3.75, 9.15)); m.lathe(p + Z * .55, Z, [(0, .26), (.10, .30), (.9, .22)], M('red'), 14); m.lathe(p + Z * .48, Z, [(0, .34), (.12, .34)], M('white'), 16); m.ball(p + Z * .20, (.36, .22, .34), M('white'), 14, 9)
    m.tube([p + V((.02, -.02, .05)), p + V((.02, -.04, -.30)), p + V((0, -.02, -.66))], [.14, .125, .10], M('white'), 10); [m.tube([p + V((x, -.12, .10)), p + V((x, -.30, -.02)), p + V((x, -.20, .14))], .10, M('white'), 9) for x in (-.21, -.02 + .23)]; m.tube([p + V((.26, 0, .26)), p + V((.46, -.06, .10))], [.11, .09], M('white'), 9); f.add('Pointer', m, p + Z * 1.4); return f
