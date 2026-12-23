"""Small surfers in the desert: their board is an ice lolly, and it is melting. The goggles belong to somebody bigger."""
import coast
from kit import *
kids = coast.load('kids', [
    (coast.cut('kids', "    m.part = 'board'; m.bone = 'board'\n", "    return m\n"), "    lolly(m, P); goggles(m, P)\n"),
    ("floaty=Paint('floaty', 'ff8a1c', .25, art='floaty', wear=0)", "floaty=Paint('floaty', '12a7b5', .25, art='floaty-desert', wear=0)"),
    ("deck=Paint('board', YELLOW, .3, art='board-small', wear=.5), fin=Paint('fin', VIOLET, .4, wear=.3)", "ice=Paint('ice', 'ff5c93', .14, art='lolly-a', wear=0, grain=.35, ao=.25), drip=Paint('drip', 'ff5c93', .14, wear=0, grain=.2, ao=.2), stick=Paint('stick', 'f3d9a4', .6, art='stick', wear=.2), frame=Paint('goggles', VIOLET, .35, wear=.15), band=Paint('strap', '35207a', .6, wear=0), lens=Paint('goggle glass', '18c4d4', .08, art='lens-desert', wear=0, ao=.1)"),
    ("('floaty', 'ff8a1c', 0), ", "")], dict(lolly=lambda m, P: lolly(m, P), goggles=lambda m, P: goggles(m, P)))
from kids import *
TOP = 1.150      # middle of the ice, above the hands


def lolly(m, P):
    """As long as the surfboard, so every grip and every clip still fits. Front is -Y. Somebody already took a bite."""
    m.part = 'lolly'; m.bone = 'board'; T, W = .046, .176
    rows = [(-.612, .050, -.075, .55), (-.590, .100, -.055, .85), (-.545, .112, -.060, 1), (-.500, .100, -.072, 1), (-.455, .118, -.056, 1), (-.415, .168, -.006, 1), (-.10, W, 0, 1), (.27, W, 0, 1), (.305, .166, 0, .8)]
    n = 10; m.loft([((x, y, TOP), X * w, Z * T * t) for y, w, x, t in rows], P['ice'], n, k=.62, art=lambda p, u, f: ((.25 if .25 < f < .75 else .75) + p[0] * 1.2, 1 - (.31 - p[1]) / .93))
    m.tube([(0, .28, TOP), (0, .52, TOP), (0, .565, TOP)], [(.042, .015), (.042, .015), (.026, .013)], P['stick'], 6, axis=X, cap=2)
    for x, y, l, r in ((-.105, -.555, .085, .019), (.128, -.375, .12, .024), (-.168, -.22, .07, .018)): z = TOP - T * .55; m.tube([(x, y, z), (x, y, z - l * .55), (x, y, z - l * .82), (x, y, z - l)], [r * .95, r * .55, r * 1.05, r * .3], P['drip'], 5, cap=2)


def goggles(m, P):
    """Pushed up on the forehead, two sizes too big and a bit crooked."""
    m.part = 'goggles'; m.bone = 'head'; a, h = .235, .47; M0 = m.M; m.M = at((0, 0, .435)) @ at((0, 0, h * .955), rot(-4, 7, 0)); pw = lambda v, e: math.copysign(abs(v) ** e, v); n = 12
    def q(t, r, out=0): u, w = pw(cos(t), .7) * r, pw(sin(t), .8) * r; w = w * (1 - .42 * max(0, 1 - abs(u) * 3.2)) if w < 0 else w; return V((a * .92 * u, a * (-1.17 + .36 * u * u) - out, .078 * w))
    m.tube([(a * 1.035 * sin(t), a * (.05 - 1.10 * cos(t)), -.055 * (1 - cos(t)) / 2) for t in [tau * i / 12 for i in range(12)]], (.021, .006), P['band'], 4, axis=(0, 0, 1), closed=True)
    m.tube([q(tau * i / n, 1) for i in range(n)], (.017, .026), P['frame'], 5, closed=True, axis=(0, 1, 0))
    R = [(m.vert(q(tau * i / n, .96, .012)), q(tau * i / n, .96)) for i in range(n)]; c = m.vert(q(0, 0, .034)); uv = lambda p: (.5 + p[0] / (a * 1.84), .5 + p[2] / .156)
    for i in range(n): u, v = R[i], R[(i + 1) % n]; m.face((c, u[0], v[0]), P['lens'], [(0, 0), (u[1][0], u[1][2]), (v[1][0], v[1][2])], [(.5, .5), uv(u[1]), uv(v[1])])
    m.M = M0


FLAVOURS = {'b': ('lolly-b', 'ffd21f'), 'c': ('lolly-c', '2f9bf0')}
def look(k):
    old = kids.small_look(k)
    def f(): old(); bpy.data.materials['ice'].node_tree.nodes['ART'].image = bpy.data.images[FLAVOURS[k][0] + '.png']; bpy.data.materials['drip'].node_tree.nodes['BASE'].outputs[0].default_value = rgb(FLAVOURS[k][1])
    return f
ENEMY = {**kids.ENEMY, 'looks': {'b': look('b'), 'c': look('c')}}
