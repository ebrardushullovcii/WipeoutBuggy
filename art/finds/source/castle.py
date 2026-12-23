"""King of the Sandcastle. One smooth hill you can drive up from every side, flat on top. Everything that looks like a castle is soft: it squashes and pops up again."""
from base import *
TOP, H, FOOT = 5.6, 2.7, 15.0      # radius of the flat top, its height, radius at the ground


def height(r):
    """Steepest place 21 degrees, no kink at the top or at the foot."""
    t = min(1, max(0, (r - TOP) / (FOOT - TOP))); s = t * t * (3 - 2 * t); return H * (1 - (.80 * s + .20 * t)) if t < 1 else 0
RINGS = (15.6, 15, 14.3, 13.4, 12.4, 11.4, 10.4, 9.4, 8.4, 7.5, 6.8, 6.2, 5.6, 5.0)
def ring(m, prof, mat, n=72): m.lathe((0, 0, 0), Z, prof, mat, n, cap=False)
def tower(m, c, r, h, s='sand', n=22, k=7):
    """One bucket turned upside down."""
    c = V(c); m.lathe(c, Z, [(-.5, r * 1.14), (0, r * 1.1), (h * .5, r * 1.0), (h * .93, r * .9), (h, r * .85)], M(s), n)
    for i in range(k): a = tau * i / k; m.box(c + V((r * .72 * cos(a), r * .72 * sin(a), h + r * .15)), (r * .17, r * .20, r * .20), M(s), r * .06, rz(degrees(a)))
    for z in (.5, .84): m.lathe(c + Z * h * z, Z, [(-.035 * h, r * (1.09 - .19 * z)), (0, r * (1.18 - .19 * z)), (.035 * h, r * (1.08 - .19 * z))], M('sandd'), n)


def hill():
    f = Find('Hill'); m = kit.Mesh(); ring(m, [(height(r) - (.9 if r > FOOT + .1 else 0), r) for r in RINGS if r >= 5.6], M('sand')); ring(m, [(H, 5.6), (H + .012, 5.35), (H + .012, 5.05)], M('sandd')); m.lathe((0, 0, 0), Z, [(H - .2, 5.06), (H + .010, 5.06)], M('sand'), 72); f.add('Hill', m)
    m = kit.Mesh()      # everything here is at most three centimetres high: bricks, and a road of planks on every side
    for i in range(56):
        a = tau * (i + .5) / 56
        for r in (6.35, 7.15):
            b = a + (tau / 112 if r > 7 else 0)
            if min(abs((b - k * pi / 2 + pi) % tau - pi) for k in range(5)) * r < 2.3: continue
            p = V((r * cos(b), r * sin(b), height(r) + .008)); m.box(p, (.33, .29, .022), M('sandd'), .018, rz(degrees(b)) @ ry(degrees(atan2(height(r - .3) - height(r + .3), .6))))
    for k in range(4):
        a = k * pi / 2; d, s = V((cos(a), sin(a), 0)), V((-sin(a), cos(a), 0)); rr = np.arange(14.2, 5.75, -.46)
        for i, r in enumerate(rr): e = r - .40; m.sheet([[d * q + s * x + Z * (height(q) + .024) for x in (-1.9 + .06 * (i % 3), 0, 1.9 - .05 * (i % 2))] for q in (r, (r + e) / 2, e)], M('wood' if i % 2 else 'straw'), .05)
    f.add('Pattern', m)
    f.collision = [[(height(r) - (.9 if r > FOOT + .1 else 0), r) for r in RINGS if r >= 5.6]]; return f


def big_tower():
    """Stands four times on the slope, 9.6 m from the middle. Origin on the sand."""
    f = Find('Tower'); m = kit.Mesh(); tower(m, (0, 0, 0), 1.2, 2.7); f.add('Low', m); m = kit.Mesh(); tower(m, (0, 0, 2.62), .76, 1.55); m.box((0, -.755, 3.35), (.13, .04, .24), M('sandd'), .04); m.lathe((0, -.74, 3.59), -Y, [(-.03, .13), (.055, .13)], M('sandd'), 12)
    for x, z, k in ((.55, 1.05, .16), (-.62, 1.75, .13), (.1, .62, .12)): d = V((x, -sqrt(max(.1, 1.17 ** 2 - x * x)), z)); n = V((d.x, d.y, 0)).normalized(); [m.ball(d + n * .02 + V((n.y * q, -n.x * q, abs(q) * -.9 + .05)) * k * 1.0, (k * .26, k * .26, k * .5), M('pink'), 8, 5) for q in (-.55, -.28, 0, .28, .55)]
    f.add('High', m, (0, 0, 2.62), 'Low'); m = kit.Mesh(); m.tube([(0, 0, 4.0), (0, 0, 6.9)], .055, M('white'), 9); m.ball((0, 0, 6.94), .13, M('gold'), 12, 7); f.add('Pole', m, (0, 0, 4.1), 'High'); return f
def flag():
    """One flag for each quarter of the 30 seconds. Six pieces in a row, so it can wave. White here, the game gives it a colour."""
    f = Find('Flag'); par = None; n = 6; L = 1.75; h = lambda u: .62 * (1 - .82 * u)
    for i in range(n):
        a, b = i / n, (i + 1.04) / n; m = kit.Mesh(); m.sheet([[(.05 + L * a, 0, -h(a) * s), (.05 + L * b, 0, -h(min(1, b)) * s)] for s in (0, 1, 2)], M('white'), .03); f.add('Cloth_%d' % (i + 1), m, (.05 + L * a, 0, -h(a)), par); par = 'Cloth_%d' % (i + 1)
    return f
def small_tower():
    f = Find('Small'); m = kit.Mesh(); tower(m, (0, 0, 0), .66, 1.25, n=16, k=6); f.add('Low', m); return f
def crown():
    """Floats 5.2 m above whoever stands on top."""
    f = Find('Crown'); m = kit.Mesh(); c = V((0, 0, 0)); m.lathe(c, Z, [(0, .98), (.0, 1.08), (.10, 1.11), (.22, 1.08), (.34, 1.11), (.34, 1.0)], M('gold'), 36, closed=True)
    for i in range(7): a = tau * i / 7; b = lambda da, z, r=1.05: c + V((r * cos(a + da), r * sin(a + da), z)); m.sheet([[b(q, .30) for q in np.linspace(-.42, .42, 5)], [b(q, .66, 1.10) for q in np.linspace(-.22, .22, 5)], [b(q, 1.04, 1.19) for q in np.linspace(-.02, .02, 5)]], M('gold'), .08); m.ball(b(0, 1.12, 1.17), .14, M(('red', 'teal')[i % 2]), 12, 7); m.ball(b(.449, .17, 1.10), (.09, .09, .11), M(('teal', 'red', 'green')[i % 3]), 10, 6)
    m.ball((0, 0, .30), (.92, .92, .42), M('velvet'), 20, 8); f.add('Crown', m, (0, 0, .4)); return f


def squash(t):      # driven over at 0.0, back at 1.6
    z = K(t, (0, 1), (.10, .10), (.55, .12), (.80, 1.28), (1.0, .88), (1.2, 1.06), (1.5, 1)); w = K(t, (0, 1), (.10, 1.42), (.55, 1.38), (.80, .86), (1.0, 1.06), (1.2, .98), (1.5, 1)); a = 16 * shake(t, .75, 2.2, 3); return dict(Low=dict(size=(w, w, z)), High=dict(rot=(a, a * .5, 0), size=(w, w, z)), Pole=dict(rot=(-a * 1.6, 0, 0), size=(1, 1, K(t, (0, 1), (.1, .3), (.55, .3), (.8, 1.1), (1.1, 1)))))
def small_squash(t): return dict(Low=squash(t)['Low'])
def breathe(t): return dict(High=(.6 * S(t, 4), .6 * S(t, 4, .25), 0), Pole=(1.2 * S(t, 2), 1.2 * S(t, 2, .25), 0))
def wave(t): return {'Cloth_%d' % i: (0, 0, (5 + 3.2 * i) * sin(tau * t / 1.0 - i * .95)) for i in range(1, 7)}
def spin(t): return dict(Crown=dict(rot=(4 * S(t, 2), 0, 360 * t / 8), move=(0, 0, .10 * S(t, 2))))
def win(t): q = K(t, (0, 0), (.25, 1), (.5, 0), (.7, .35), (.9, 0)); return dict(Crown=dict(rot=(0, 0, K(t, (0, 0), (1.2, 360))), move=(0, 0, .9 * q), size=1 + .35 * q))
CLIPS = {'Tower': dict(Sway=Clip(4, breathe, True, 'Nearly nothing, so it feels soft'), Squash=Clip(1.6, squash, False, 'Something drives through: flat for half a second, then it pops up')), 'Small': dict(Squash=Clip(1.6, small_squash, False, 'The same for the small towers')), 'Flag': dict(Wave=Clip(1, wave, True, 'Waves. The game raises it 2.2 m along the pole')), 'Crown': dict(Float=Clip(8, spin, True, 'Above the king'), Win=Clip(1.2, win, False, 'After 30 seconds'))}
FINDS = dict(Hill=hill, Tower=big_tower, Flag=flag, Small=small_tower, Crown=crown)
def spots():      # (kind, place, turn)
    o = []
    for i in range(4):
        a = pi / 4 + i * pi / 2; o.append(('Tower', (9.6 * cos(a), 9.6 * sin(a), height(9.6) - .12), degrees(a) + 90))
        for j in (-1, 1): b = a + j * .30; o.append(('Small', (8.3 * cos(b), 8.3 * sin(b), height(8.3) - .08), degrees(b) + 90))
    return o
