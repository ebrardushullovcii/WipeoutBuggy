"""Small surfers on the moon: whoever has no helmet blows one. Their head sits in a bubble of chewing gum, the next bubble pulls them along, and the board is a stick of the same gum, half unwrapped."""
import borrow; from borrow import coast
from kit import *
kids = coast.load('kids', [
    (coast.cut('kids', "    m.part = 'board'; m.bone = 'board'\n", "    return m\n"), "    stick(m, P); hood(m, P); balloon(m, P)\n"),
    ("floaty=Paint('floaty', 'ff8a1c', .25, art='floaty', wear=0)", "floaty=Paint('floaty', 'e4ecf6', .25, art='floaty-moon', wear=0)"),
    ("deck=Paint('board', YELLOW, .3, art='board-small', wear=.5), fin=Paint('fin', VIOLET, .4, wear=.3)", "stick=Paint('stick', 'ff78b4', .6, art='gum-a', wear=0, grain=.4, ao=.3), foil=Paint('foil', 'd3dfec', .22, metal=.3, wear=0), gum=Paint('gum', 'ff5fa8', .16, wear=0, grain=.3, ao=.5), shine=Paint('gum shine', 'ffe3f0', .1, wear=0, ao=0, grain=0), deep=Paint('gum inside', 'd92f7c', .5, wear=0, ao=.6), wire=Paint('string', 'fffdf4', .6, wear=0)"),
    ("('floaty', 'ff8a1c', 0), ", "")], dict(stick=lambda *k: stick(*k), hood=lambda *k: hood(*k), balloon=lambda *k: balloon(*k)))
from kids import *
TOP = 1.142      # middle of the board, above the hands


def stick(m, P):
    """As long and wide as the surfboard, so every grip and every clip still fits. Front is -Y."""
    m.part = 'board'; m.bone = 'board'; T = .030; wave = lambda y: .016 * sin(y * 15)
    rows = [(-.625, .165), (-.60, .178), (-.40, .180), (-.22, .182), (-.02, .184), (.10, .186)]
    m.loft([((0, y, TOP + (wave(y) if y < -.3 else 0)), X * w, Z * T * (1 if i else .6)) for i, (y, w) in enumerate(rows)], P['stick'], 8, k=.45, cap=1, art=lambda p, u, f: ((.75 if .25 < f < .75 else .25) + .25 * p[0] / .19, 1 - (p[1] + .625) / 1.05))
    m.loft([((0, y, TOP), X * w, Z * t) for y, w, t in ((.02, .195, .040), (.05, .200, .044), (.40, .200, .044), (.43, .19, .03))], P['stick'], 8, k=.45, cap=2, art=lambda p, u, f: ((.75 if .25 < f < .75 else .25) + .25 * p[0] / .205, 1 - (p[1] + .625) / 1.05))
    for s in (1, -1): m.tube([(s * .10, .04, TOP + .042), (s * .115, -.03, TOP + .085), (s * .125, -.11, TOP + .075)], [(.095, .008), (.085, .008), (.035, .006)], P['foil'], 4, axis=X, cap=2)      # torn open


def hood(m, P):
    """The bubble burst over the head and stayed there."""
    m.part = 'hood'; m.bone = 'head'; M0 = m.M; a = .235; m.M = at((0, .055, .715), rot(76)); R = 1.56 * a; ball = lambda z: sqrt(max(0, R * R - z * z)); q = .30 * a      # up is now forward
    wob = lambda p, i: V(p) * (1 + .05 * sin(3 * atan2(p[1], p[0]) + i)) if i > 2 else V(p)
    m.loft([((0, 0, z), X * r, Y * r) for z, r in ((-R, 0), (-R * .82, ball(R * .82)), (-R * .35, ball(R * .35)), (q, ball(q)), (q + .035, ball(q) + .010), (q + .040, ball(q) - .045), (-.25 * a, 1.20 * a))], [P['gum']] * 5 + [P['deep']], 12, cap=0, fn=wob)
    m.ball((-.19, -.215, -.10), (.075, .045, .03), P['shine'], 6, 3, rot(0, 0, 40)); m.M = M0
    c = V((.07, .10, 1.06)); m.ball(c, (.115, .105, .10), P['gum'], 7, 4)      # and a small one that didn't


def balloon(m, P):
    """The next bubble. It stands as high as the others' heads, so they get seen in a crowd. It is tied to the nose of the board, where it stays clear of head and ground when the board slams down."""
    m.part = 'balloon'; m.bone = 'board'; A = V((0, -.50, TOP)); C = V((.05, -.36, TOP + .80)); m.tube([A, A.lerp(C, .5) + V((.03, 0, 0)), C - Z * .17], .013, P['wire'], 3, axis=X, cap=0)
    m.loft([(C + Z * z, X * r, Y * r) for z, r in ((-.235, .055), (-.20, .018), (-.15, .105), (-.02, .215), (.12, .225), (.225, .130), (.262, 0))], P['gum'], 9, cap=1); m.ball(C + V((-.12, -.15, .13)), (.05, .025, .065), P['shine'], 5, 3, rot(0, 0, 35))


GUMS = {'b': ('gum-b', '3fd0a0', 'd9fff0', '129068'), 'c': ('gum-c', '8f6bff', 'ece4ff', '5a34c8')}
def look(k):
    old = kids.small_look(k); art, gum, shine, deep = GUMS[k]
    def f():
        old(); bpy.data.materials['stick'].node_tree.nodes['ART'].image = bpy.data.images[art + '.png']
        for n, c in (('gum', gum), ('gum shine', shine), ('gum inside', deep), ('stick', gum)): bpy.data.materials[n].node_tree.nodes['BASE'].outputs[0].default_value = rgb(c)
    return f
ENEMY = {**kids.ENEMY, 'looks': {'b': look('b'), 'c': look('c')}}
