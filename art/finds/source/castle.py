"""King of the Sandcastle. One smooth hill you can drive up from every side, flat on top. Everything that looks like a castle is soft: it squashes and pops up again."""
from base import *
TOP, H, FOOT = 5.4, 2.7, 14.5      # radius of the flat top, its height, radius at the ground


def height(r):      # steepest place 21 degrees, no kinks at the top or the foot
    t = min(1, max(0, (r - TOP) / (FOOT - TOP))); s = t * t * (3 - 2 * t); return H * (1 - (.75 * s + .25 * t)) if t < 1 else 0
def ring(m, prof, mat, n=72): m.lathe((0, 0, 0), Z, prof, mat, n, cap=False)
def tower(m, c, r, h, s='sand', n=20):
    """One bucket turned upside down."""
    c = V(c); m.lathe(c, Z, [(-.6, r * 1.12), (0, r * 1.1), (h * .92, r * .9), (h, r * .86)], M(s), n); k = 7
    for i in range(k): a = tau * i / k; m.box(c + V((r * .70 * cos(a), r * .70 * sin(a), h + r * .16)), (r * .17, r * .20, r * .20), M(s), r * .05, rz(degrees(a)))
    m.lathe(c + Z * h * .52, Z, [(-.05 * h, r * 1.02), (0, r * 1.07), (.05 * h, r * 1.0)], M('sandd'), n)


def castle():
    f = Find('Castle'); m = kit.Mesh(); ring(m, [(height(r) - (.9 if r > FOOT else 0), r) for r in (FOOT + .5, FOOT, 13.6, 12.6, 11.4, 10.2, 9.0, 7.9, 7.0, 6.2, 5.7)], M('sand')); ring(m, [(height(5.7), 5.7), (H + .02, TOP - .25)], M('sandd')); m.lathe((0, 0, 0), Z, [(H - .2, TOP - .2), (H + .02, TOP - .22)], M('sand'), 72); f.add('Hill', m)
    m = kit.Mesh()      # wall pattern, only two centimetres high: windows and a drawbridge road on every side
    for i in range(48):
        a = tau * (i + .5) / 48
        if min(abs((a - k * pi / 2 + pi) % tau - pi) for k in range(5)) < .17: continue
        r = 6.6; p = V((r * cos(a), r * sin(a), height(r) + .015)); m.box(p, (.30, .22, .03), M('sandd'), .02, rz(degrees(a)) @ ry(17))
    for k in range(4):
        a = k * pi / 2; d = V((cos(a), sin(a), 0)); s = V((-sin(a), cos(a), 0)); m.sheet([[d * r + s * x * (1 + .03 * (r - TOP)) + Z * (height(r) + .03) for x in (-1.7, -.6, .6, 1.7)] for r in (13.8, 12, 10.4, 9, 7.8, 6.8, 5.6)], M('straw'), .05)
    f.add('Pattern', m)
    for i in range(4):
        a = pi / 4 + i * pi / 2; c = V((9.0 * cos(a), 9.0 * sin(a), height(9.0) - .15)); m = kit.Mesh(); tower(m, c, 1.15, 2.6); tower(m, c + Z * 2.5, .72, 1.5); f.add('Tower_%d' % i, m, c)
        t = c + Z * 4.05; m = kit.Mesh(); m.tube([t, t + Z * 2.5], .05, M('white'), 8); m.ball(t + Z * 2.54, .11, M('gold'), 10, 6); f.add('Pole_%d' % i, m, t, 'Tower_%d' % i); m = kit.Mesh(); k = ('red', 'teal', 'yellow', 'green')[i]
        m.sheet([[t + V((.05 + x * 1.35, .12 * sin(x * 5), 2.42 - z * (1 - .8 * x) * .85 - .42 * x * 1)) for x in np.linspace(0, 1, 7)] for z in (0, .5, 1)], M(k), .03); f.add('Flag_%d' % i, m, t + Z * 2.0, 'Pole_%d' % i)
        for j in (-1, 1): b = a + j * .33; q = V((8.6 * cos(b), 8.6 * sin(b), height(8.6) - .12)); m = kit.Mesh(); tower(m, q, .62, 1.15, n=14); f.add('Small_%d%s' % (i, 'ab'[j > 0]), m, q)
    # whoever stands on top wears this, high above the car
    m = kit.Mesh(); c = V((0, 0, H + 5.2)); m.lathe(c, Z, [(0, .95), (.0, 1.05), (.32, 1.10), (.32, 1.0)], M('gold'), 30, closed=True)
    for i in range(7): a = tau * i / 7; b = lambda da, z, r=1.05: c + V((r * cos(a + da), r * sin(a + da), z)); m.sheet([[b(-.40, .28), b(0, .28), b(.40, .28)], [b(-.02, 1.0, 1.18), b(0, 1.02, 1.18), b(.02, 1.0, 1.18)]], M('gold'), .08); m.ball(b(0, 1.08, 1.17), .13, M(('red', 'teal')[i % 2]), 10, 6)
    f.add('Crown', m, c + Z * .4)
    # a proud little crab with bucket and spade keeps the time
    return f
