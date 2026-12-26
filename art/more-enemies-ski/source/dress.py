"""Winter clothes for the ski valley's other enemies: python dress.py [breaker small kite carrier goose]

Opens the finished model of the coast (the breaker: of the dam), leaves that file as it is, and writes ../<name>-ski.blend. Bones, clips, mesh names and distances stay the same.
Three things happen to each: some old parts go, old paint gets a new colour, and new parts are added. The new parts take their colours from a small empty corner of the same picture, so everybody is still one mesh with one paint.
One unit is a metre, forward is -Y. Needs Blender's Python (bpy), NumPy and Pillow."""
import colorsys, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; OUT = HERE.parent; ART = OUT.parent; sys.path[:0] = [str(ART / 'map-redwater/look')]
import bpy, bmesh, mathutils, numpy as np
from PIL import Image, ImageDraw, ImageFont
from brush import *

RED, CREAM, TEAL, YELLOW, PINK, NAVY, ICE, ICE2, SNOW, SHADE, ORANGE, WOOD, DARK = 'e23a3a', 'fff3dc', '1fa7a0', 'ffb92e', 'ff4f8b', '20324d', 'b4e2f7', '62b0ec', 'f6f8fc', 'bcd3f1', 'ff8a1c', 'c07a3e', '7a4424'


# No more triangles than the coast's own lighter versions, because these three come in crowds or are drawn from far away. Whatever the new parts need is taken off the old ones.
LIMIT = dict(small={1: 899, 2: 291}, kite={2: 1098}, goose={2: 1195})


# ---------------------------------------------------------------- shapes
class Batch(Batch):
    plain = False           # for the versions with a limit: boxes without their bevel, 12 triangles and not 44
    def box(s, p, d, col, M=None, ch=.05, edge=1.16):
        if not Batch.plain: return super().box(p, d, col, M, ch, edge)
        x, y, z = (q / 2 for q in d); s.add([(p[0] + i * x, p[1] + j * y, p[2] + k * z) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)], [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]], col, False, M, .02, p)


def ball(b, c, r, n, col, squash=1., lumps=0., M=None):
    """A ball, a little lumpy if it's snow. col from the bottom up."""
    m = max(4, n // 2 + 1); q = [(max(.001, sin(pi * i / m)) * r * (1 + lumps * sin(i * 2.7 + c[0] * 9)), -cos(pi * i / m) * r * squash) for i in range(m + 1)]; b.lathe(q, n, [col[min(len(col) - 1, i * len(col) // m)] for i in range(m)] if isinstance(col, list) else col, (at(*c) if M is None else at(*c) @ M), True, (False, False))
def icicle(b, p, l, r, n): b.lathe([(r * .1, -l), (r * .55, -l * .55), (r, -l * .06), (r * .8, .3 * r), (.001, .6 * r)], n, [ICE2, ICE, ICE, SNOW], at(*p), True, (False, False))
def plank(b, M, l, w, t, col, edge, n, tip=.22):
    """A ski that points to -Y, with its tip bent up."""
    b.box((0, 0, 0), (w, l, t), col, M, t * .3); n > 6 and b.box((0, l * .02, t * .55), (w * .55, l * .30, t * .5), edge, M, t * .2)
    c = [(-l / 2 + .01, 0), (-l / 2 - tip * .5, tip * .16), (-l / 2 - tip * .85, tip * .5), (-l / 2 - tip, tip)][::(1 if n > 6 else 3)]; ws = [w / 2, w / 2, w * .4, w * .15][::(1 if n > 6 else 3)]
    for up in (t / 2, -t / 2): L, R = ([(s * q, y, z + up) for (y, z), q in zip(c, ws)] for s in (-1, 1)); b.ribbon(*((L, R) if up < 0 else (R, L)), edge, M)
def ring(b, c, a, r, n, m, cols, fn=None):
    """A scarf: round the Z axis at c, half widths a, thickness r."""
    P = [V((c[0] + a[0] * cos(tau * i / n), c[1] + a[1] * sin(tau * i / n), c[2])) for i in range(n + 1)]; b.tube([fn(p) if fn else p for p in P], r, m, [cols[(i // max(1, n // 12)) % len(cols)] for i in range(n)], None, True, False)
def fur(b, pts, l, r, col, n):
    """Tufts: (place, direction) each."""
    for i, (p, d) in enumerate(pts): d = V(d).normalized(); M = at(*p) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); b.lathe([(r, -r * .4), (r * .75, l * .4), (.004, l * (1 + .25 * sin(i * 2.4)))], n, [col[i % len(col)]] * 2, M, True, (False, False))
def one(name): return lambda p: {name: 1}


# ---------------------------------------------------------------- who wears what. k: 0 near, 1 and 2 (3) are the lighter versions
def breaker(k):     # brought his own ammunition
    n = (22, 12, 8, 5)[k]; out = []
    for s, e in ((1, 'L'), (-1, 'R')):
        b = Batch(3); c = (s * 1.09, -.80, .90); ball(b, c, .45, n, [SHADE, 'dce8f8', SNOW, SNOW, SNOW, SNOW], .96, .012)
        if k < 2: r = Random(5); [ball(b, V(c) + V((cos(a) * cos(h), sin(a) * cos(h), sin(h))) * .43, q, 7 if k == 0 else 4, SNOW, .7) for a, h, q in ((r.uniform(0, tau), r.uniform(-.7, 1.2), r.uniform(.05, .11)) for _ in range((14, 5)[k]))]
        out.append((one('hand.' + e), b))
    b = Batch(4)
    if k < 3: [icicle(b, (s * x, y, z), l, .030, (8, 5, 4)[k]) for s in (1, -1) for x, y, z, l in ((.12, -.79, 2.02, .16), (.21, -.77, 2.01, .24), (.31, -.72, 2.02, .13))]; icicle(b, (.0, -.80, 1.74), .16, .035, (8, 5, 4)[k])
    out.append((one('head'), b)); return out
def small(k):       # three penguins came down from the kindergarten slope. One of them is real
    n = (18, 7, 5)[k]; out = []; b = Batch(3); H = at(0, .015, .69) @ rot('X', 90)                  # the hood goes round the head, open in front
    R = (.285, .31); A = [radians(q) for q in ((4, 30, 58, 86, 104), (4, 52, 102), (4, 60, 106))[k]]; prof = [(R[0] * sin(a), -R[1] * cos(a)) for a in A]; H2 = H @ mathutils.Matrix.Diagonal((1, 1.04, 1, 1)); b.lathe(prof, n, NAVY, H2, True, (True, False))
    rim = [V((prof[-1][0] * cos(tau * i / n), .015 - prof[-1][1], .69 + prof[-1][0] * 1.04 * sin(tau * i / n))) for i in range(n + 1)]; k < 2 and b.tube(rim, .030, (6, 3)[k], CREAM, None, True, False)
    b.lathe([(.085, 0), (.080, .06), (.045, .15), (.004, .205)][::(1, 3, 3)[k]], (10, 4, 3)[k], ORANGE, at(0, -.09, .985) @ rot('X', 98) @ mathutils.Matrix.Diagonal((1.15, .62, 1, 1)))
    for s in (1, -1):
        if k == 0: ball(b, (s * .125, -.055, 1.005), .062, 10, 'ffffff'); ball(b, (s * .118, -.105, 1.015), .026, 8, DARK_)
        elif k == 1: b.lathe([(.004, -.062), (.058, -.02), (.058, .03), (.004, .062)], 5, 'ffffff', at(s * .125, -.055, 1.005), True, (False, False)); b.box((s * .118, -.112, 1.015), (.036, .02, .04), DARK_)
        else: b.ribbon([(s * .12 - .045, -.105, .965), (s * .12 - .045, -.105, 1.055)], [(s * .12 + .045, -.105, .965), (s * .12 + .045, -.105, 1.055)], 'ffffff')
    if k == 0: fur(b, [((0, .06, .995), (0, .35, 1)), ((.03, .08, .985), (.4, .5, 1)), ((-.03, .08, .985), (-.4, .5, 1))], .085, .024, [YELLOW], 6)
    out.append((one('head'), b)); b = Batch(4)
    b.lathe([(.10, .17), (.165, .22), (.180, .30), (.150, .40), (.10, .47)][::(1, 2, 2)[k]], n, NAVY, at(0, .012, 0), True); b.lathe([(.02, -.10), (.085, -.07), (.118, .0), (.105, .07), (.02, .115)][slice(0, 5) if k == 0 else slice(1, 4)], (12, 6, 4)[k], CREAM, at(0, -.052, .315) @ mathutils.Matrix.Diagonal((1, 1.19, 1, 1)), True, (k == 0, k == 0))
    if k == 0: b.lathe([(.05, 0), (.03, .07), (.003, .12)], 8, NAVY, at(0, .16, .24) @ rot('X', -70))
    out.append((one('body'), b))
    for s, e in ((1, 'L'), (-1, 'R')):      # big orange feet, and a mitten each
        b = Batch(5)
        for t in ((-26, 0, 26) if k == 0 else (-16, 16) if k == 1 else (0,)): b.box((0, -.085, .018), ((.062, .08, .17)[k], .19, .034), ORANGE, at(s * .10, .015, .008) @ rot('Z', t + s * 6), .012)
        k == 0 and ball(b, (s * .10, .02, .055), .060, 8, ORANGE, .8); out.append((one('leg.' + e), b))
        b = Batch(6); k < 2 and ball(b, (s * .20, -.005, 1.075), .072, (9, 4)[k], NAVY, .9); out.append((one('arm.' + e), b))
    b = Batch(7); r = Random(2); m = (14, 8, 5)[k]; edge = [(.20 * (1 + r.uniform(-.13, .10)) * cos(tau * i / m), -.035 + .575 * (1 + r.uniform(-.08, .03)) * sin(tau * i / m)) for i in range(m)]      # they carry an ice floe
    pts = [(x * q, y * q, z) for q, z in ((.90, 1.125), (1, 1.165), (.97, 1.205))[::(1, 2, 2)[k]] for x, y in edge]; h = len(pts) // m - 1; F = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(h) for j in range(m)]; b.add(pts, F + [list(range(m))[::-1], list(range(h * m, (h + 1) * m))], ([ICE2] * m + [ICE] * m if k == 0 else [ICE] * m) + [ICE2, SNOW], False)
    if k < 2: ball(b, (.05, .22, 1.20), .10, (10, 5)[k], SNOW, .55); k == 0 and ball(b, (-.06, .10, 1.20), .07, 8, SNOW, .5)
    M = at(-.02, -.24, 1.235) @ rot('Z', 24); k < 2 and b.lathe([(.004, -.17), (.045, -.09), (.055, 0), (.030, .11), (.008, .14)], (8, 4)[k], [ORANGE, YELLOW, YELLOW, ORANGE], M @ rot('X', 90) @ mathutils.Matrix.Diagonal((.6, 1, 1, 1))); k < 2 and b.box((0, .155, 0), (.03, .06, .12), ORANGE, M, .01)
    out.append((one('board'), b)); return out
def kite(k):        # the chair didn't stop at the top
    n = (12, 8, 6)[k]; out = []; b = Batch(3); up = 4.06; w = .92                                    # seat, back, hanger and grip, all on the kite's own bone
    for i in range((4, 2, 1)[k]): m = (4, 2, 1)[k]; b.box((0, -.62 + (i + .5) * .84 / m, up), (w * 2, .84 / m - .035, .085), (WOOD, 'd99550')[i % 2], None, .02)
    for i in range((3, 2, 1)[k]): m = (3, 2, 1)[k]; b.box((0, .32 + .05 * i, up + .26 + (i + .5) * .62 / m - .1), (w * 2, .075, .62 / m - .035), (RED, CREAM, RED)[i], rot('X', 0), .02)
    for s in (1, -1): q = [(s * w, -.66, up + .36), (s * w, -.66, up - .03), (s * w, .30, up - .04), (s * w, .44, up + .75), (s * w * .55, .28, up + 1.12), (0, .10, up + 1.24)]; b.tube(q if k < 2 else [q[0], q[1], q[3], q[5]], (.045, .045, .06)[k], (8, 5, 3)[k], NAVY, None, True, k < 2)
    b.tube([(-w, -.66, up + .36), (w, -.66, up + .36)], .05, (8, 5, 3)[k], YELLOW, None, True, k < 2)                   # the bar that nobody closed
    b.tube([(0, .10, up + 1.22), (0, .10, up + 1.62)], .06, (8, 5, 3)[k], NAVY, None, True, k < 2); b.box((0, .10, up + 1.68), (.20, .62, .20), YELLOW, None, .04)
    if k < 2:
        for y in (-.12, .32): b.lathe([(.15, -.05), (.17, 0), (.15, .05)], n, [TEAL, CREAM], at(.0, y, up + 1.84) @ rot('Y', 90))
        b.tube([(0, -.72, up + 1.70), (0, -.30, up + 1.72), (0, .52, up + 1.72), (0, .80, up + 1.56), (.10, .98, up + 1.62)], .032, 5, DARK_)       # and a piece of the rope came along
    m = (12, 8, 4)[k]; ball(b, (-.50, -.12, up + .07), .30, m, SNOW, .5); ball(b, (.42, .02, up + .07), .36, m, SNOW, .5); k < 2 and ball(b, (-.02, .05, up + .05), .22, m, [SHADE, SNOW], .5); b.box((0, .465, up + .47), (.62, .03, .40), YELLOW, None, .01)
    if k == 0: b.text('7', .40, NAVY, at(0, .49, up + .47) @ rot('Z', 180) @ rot('X', 90), .03); [icicle(b, (x, -.60, up - .04), l, .035, 7) for x, l in ((-.7, .22), (-.52, .13), (.3, .17), (.62, .26), (.76, .12))]
    out.append((one('kite'), b))
    for s, e in ((1, 'L'), (-1, 'R')):      # lost skis make good wings
        def bone(p, e=e): t = min(1, max(0, (abs(p.x) - 1.65) / .5)); return {'fin_1.' + e: 1 - t, 'fin_2.' + e: t}
        b = Batch(4)
        for i, (y, l, a, c) in enumerate(((-.62, 2.0, 6, RED), (-.18, 1.85, -4, TEAL), (.24, 1.6, -15, YELLOW))):
            M = at(s * 1.72, y, 4.32) @ rot('Z', s * (90 + a)) @ rot('X', -9); m = (3, 2, 1)[k]      # cut in pieces, so they can flap
            for j in range(m): b.box((0, (j + .5) * l / m - l / 2, 0), (.235, l / m, .055), c, M, .0 if m > 1 else .01, 1.0)
            k < 2 and b.box((0, .1, .05), (.16, .4, .05), CREAM, M, .01); t = [(-l / 2, 0, .1175), (-l / 2 - .16, .06, .10), (-l / 2 - .28, .20, .04)]
            for q in (.028, -.028): L, R = ([(u * x, yy, z + q) for yy, z, x in t] for u in (-1, 1)); b.ribbon(*((L, R) if q < 0 else (R, L)), c, M)
        out.append((bone, b))
    b = Batch(8); b.tube([(0, .28, up - .03), (0, .72, 3.90), (0, 1.18, 3.64)], [.05, .09, .10], (8, 5, 3)[k], RED, None, True, k < 2); out.append((lambda p: {'kite': 1} if p.y < .5 else {'tail_1': 1}, b))      # the kite's tail is all that's left of it
    b = Batch(5); [ball(b, (s * .325, -.02, 1.86), .115, (10, 6)[k], PINK) if k < 2 else b.lathe([(.11, -.07), (.09, .08)], 5, PINK, at(s * .325, -.02, 1.86) @ rot('Y', s * 90)) for s in (1, -1)]; out.append((one('head'), b))
    if k < 2: b.tube([(.325 * cos(q), -.02, 1.93 + .46 * sin(q)) for q in np.linspace(0, pi, (12, 6)[k])], .030, (6, 4)[k], NAVY)
    b = Batch(6); ring(b, (0, 0, 1.58), (.165, .145), .062, (18, 10, 5)[k], (6, 4, 3)[k], [RED, CREAM]); b.box((.13, -.19, 1.40), (.11, .05, .30), RED, None, .01); k < 2 and b.box((.13, -.19, 1.22), (.11, .05, .08), CREAM, None, .01); out.append((one('chest'), b)); return out
def carrier(k):     # nobody at the ski school looks twice at a yeti
    n = (18, 10, 6)[k]; out = []; cols = [SNOW, SHADE, 'e4eefb']; b = Batch(3); H = at(.05, -.02, 3.42)
    A = [radians(q) for q in ((3, 28, 55, 82, 108) if k == 0 else (3, 50, 106))]; prof = [(.50 * sin(a), -.50 * cos(a)) for a in A]; b.lathe(prof, n, SNOW, H @ at(0, 0, .02) @ rot('X', 90) @ mathutils.Matrix.Diagonal((1, 1.12, 1, 1)), True, (True, False))        # his hood is the yeti's head, and the kid looks out of its mouth
    c = .50 * cos(A[-1]); y0 = -.02 + c; rad = .50 * sin(A[-1]); rim = [V((.05 + rad * cos(q), y0, 3.44 + rad * 1.12 * sin(q))) for q in np.linspace(0, tau, n + 1)]; b.tube(rim, .06, (6, 4, 3)[k], ICE2, None, True, False)
    for s in (1, -1):
        b.tube([(.05 + s * .33, .0, 3.84), (.05 + s * .56, -.02, 3.98), (.05 + s * .66, -.06, 4.22)][::(1, 1, 2)[k]], [.10, .075, .012][::(1, 1, 2)[k]], (9, 6, 4)[k], [WOOD, DARK] if k < 2 else WOOD)
        ball(b, (.05 + s * .16, -.20, 4.00), .125, (12, 7, 4)[k], 'ffffff'); ball(b, (.05 + s * .135, -.305, 4.00), .055, (8, 5, 4)[k], DARK_)
        if k < 2: b.box((.05 + s * .17, -.30, 4.125), (.25, .08, .06), ICE2, rot('Y', 0) @ at(0, 0, 0), .02)
    for x in ((-.24, -.09, .09, .24) if k < 2 else (-.2, .2)): b.lathe([(.05, 0), (.004, -.13)][::-1], (6, 4, 3)[k], 'ffffff', at(.05 + x, y0 - .04, 3.44 + sqrt(max(0, rad * rad - x * x)) * 1.12 - .02))
    if k == 0: fur(b, [((.05 + .42 * cos(a), .06, 3.46 + .46 * sin(a)), (cos(a), .5, sin(a) + .2)) for a in np.linspace(.2, pi - .2, 9)] + [((.05 + .1 * i, -.02, 3.98), (.2 * i, .1, 1)) for i in (-1, 0, 1)], .24, .085, cols, 5)
    out.append((one('head'), b))
    m = (26, 14, 7)[k]; b = Batch(4); fur(b, [((1.17 * cos(a), 1.05 * sin(a), .46), (cos(a) * .55, sin(a) * .55, -1)) for a in np.linspace(0, tau, m, False)], .27, .15, cols, (5, 4, 3)[k]); out.append((one('hem'), b))                           # shaggy all around
    b = Batch(5); fur(b, [((.80 * cos(a), .66 * sin(a), 2.93), (cos(a), sin(a), -.55)) for a in np.linspace(.15, tau + .15, (18, 10, 5)[k], False) if not 4.2 < a % tau < 5.3], .34, .17, cols, (5, 4, 3)[k]); out.append((one('top'), b))
    if k < 2:
        for s, e in ((1, 'L'), (-1, 'R')): b = Batch(6); fur(b, [((s * 1.24 + .38 * cos(a), -.40 + .38 * sin(a), 1.52), (cos(a) * .7, sin(a) * .7, -1)) for a in np.linspace(0, tau, (11, 6)[k], False)], .24, .12, cols, (5, 4)[k]); out.append((one('cuff.' + e), b))
    return out
def goose(k):       # he's dressed for it. His knight isn't
    n = (12, 8, 6)[k]; out = []; b = Batch(3)
    for s in (1, -1): b.lathe([(.05, -.06), (.17, -.03), (.185, .03), (.12, .09), (.004, .11)], n, [PINK, PINK, PINK, 'ff8fb4'], at(s * .33, -1.78, 1.70) @ rot('Y', s * 90)) if k < 2 else b.lathe([(.18, -.05), (.14, .10)], 5, PINK, at(s * .33, -1.78, 1.70) @ rot('Y', s * 90))
    b.tube([(.36 * cos(q), -1.78, 1.72 + .36 * sin(q)) for q in np.linspace(.05, pi - .05, (14, 7, 4)[k])], (.042, .042, .055)[k], (7, 5, 3)[k], NAVY, None, True, False)
    if k < 2: icicle(b, (.07, -2.52, 1.42), .20, .035, (8, 5)[k]); icicle(b, (-.10, -2.44, 1.42), .13, .03, (8, 5)[k])
    out.append((one('beak'), b)); b = Batch(4); ring(b, (0, -1.12, 1.46), (.33, .33), .10, (24, 12, 6)[k], (7, 5, 3)[k], [RED, CREAM] if k < 2 else [RED], lambda p: V((p.x, p.y, 1.46 + (p.y + 1.12) * -.62))); b.box((.34, -1.0, 1.22), (.07, .20, .52), RED, rot('X', 0), .02); k < 2 and b.box((.345, -1.0, .93), (.075, .21, .10), CREAM, None, .02); out.append((one('neck_1'), b))
    for s, e in ((1, 'L'), (-1, 'R')): b = Batch(5); plank(b, at(s * .44, -.10, -.02), 1.75, .24, .06, TEAL if s > 0 else PINK, YELLOW, n, .30); k < 2 and b.box((0, 0, 0), (.30, .12, .20), NAVY, at(s * .44, -.02, .09), .03); out.append((one('foot.' + e), b))
    b = Batch(6); P = [(-.44, .78, 1.80), (-.43, .1, 1.90), (-.42, -.9, 1.99), (-.41, -1.9, 2.03), (-.40, -2.80, 2.02)][::(1, 1, 2)[k]]; b.tube(P, [.125, .150, .112, .062, .006][::(1, 1, 2)[k]], (9, 6, 3)[k], [ICE, ICE, ICE2, SNOW][::(1, 1, 2)[k]])      # the longest icicle on the hotel
    if k == 0: [b.tube([(-.43, y, z), (-.43 + dx, y - .35, z + dz)], [.07, .006], 6, ICE) for y, z, dx, dz in ((.25, 1.90, -.16, .06), (-.35, 1.96, .10, .12), (-.8, 1.98, -.12, -.05))]
    out.append((one('noodle_1'), b)); b = Batch(7); ball(b, (0, .22, 2.72), .24, (12, 8, 4)[k], SNOW, .42); k < 2 and ball(b, (.13, .10, 2.70), .12, n, SNOW, .6); out.append((one('rider_head'), b)); return out
DARK_ = '14182a'


# ---------------------------------------------------------------- the old picture in new colours
def hsv(a): q = a.reshape(-1, 3); m, n = q.max(1), q.min(1); d = m - n; s = np.where(m > 0, d / np.maximum(m, 1e-6), 0); e = np.maximum(d, 1e-6); h = np.where(m == q[:, 0], (q[:, 1] - q[:, 2]) / e % 6, np.where(m == q[:, 1], (q[:, 2] - q[:, 0]) / e + 2, (q[:, 0] - q[:, 1]) / e + 4)) / 6; return [x.reshape(a.shape[:2]) for x in (h, s, m)]
def dye(a, where, low, high):
    """Everything in `where` goes from one colour in the shade to another in the light, so the painted folds stay."""
    v = a.max(2); q = v[where]
    if not len(q): return
    lo, hi = np.percentile(q, (3, 97)); t = np.clip((v[where] - lo) / max(.05, hi - lo), 0, 1)[:, None]; a[where] = rgb(low) * (1 - t) + rgb(high) * t
def carrier_paint(a, h, s, v, on): dye(a, on & (h > .66) & (h < .82) & (s > .3) & (v > .34), 'a9c3e8', 'f4f8ff'); dye(a, on & (h > .108) & (h < .165) & (s > .62), '3f8fd6', '8cc8f4')
def kite_paint(a, h, s, v, on): dye(a, on & (h > .86) & (h < .95) & (s > .55), 'b32232', 'e23a3a')
def breaker_paint(a, h, s, v, on): dye(a, on & (h > .56) & (h < .66) & (s > .55) & (v > .35), 'a81f2a', 'e8403c'); dye(a, on & (h > .86) & (h < .975) & (s > .07) & (s < .7) & (v > .55), 'a9c9ee', 'f6f9ff')
def small_paint(a, h, s, v, on): pass


# file, how the look's meshes start, empty corner (x, y from the top left, cells to a side, size of a cell), what goes, new colours, new parts
def gone_breaker(b, c, q): return b.startswith('hand')
def gone_small(b, c, q): return b == 'board' or b.startswith('leg') and c.z < .115 or b.startswith('arm') and c.z > 1.05 or b == 'head' and (c.z > .86 and c.y > -.2 or abs(c.x) > .225 or c.z > .64 and c.y > -.11 or c.z > .87)
def gone_kite(b, c, q): return b.startswith(('fin', )) or b == 'kite' and (c.z > 4.05 or abs(c.x) > 1.2 or c.y < -.9 or q.max() > .30)
def gone_carrier(b, c, q): return b == 'hat' or b == 'head' and c.z > 3.62 and c.y > -.2
def gone_goose(b, c, q): return b.startswith('noodle')
WHO = dict(breaker=('more-enemies-dam/tower-breaker-dam', 'tower-breaker', (761 - 64, 1853 - 64, 8, 24), gone_breaker, breaker_paint, breaker), small=('more-enemies/small-surfer', 'small-surfer', (428, 7, 5, 12), gone_small, small_paint, small),
           kite=('more-enemies/kite-surfer', 'kite-surfer', (1857, 288, 6, 24), gone_kite, kite_paint, kite), carrier=('more-enemies/crowd-carrier', 'crowd-carrier', (643, 189, 5, 16), gone_carrier, carrier_paint, carrier), goose=('more-enemies/car-hunter', 'car-hunter', (190, 114, 6, 18), gone_goose, None, goose))


def read(i): a = np.empty(i.size[0] * i.size[1] * 4, 'f'); i.pixels.foreach_get(a); return a.reshape(i.size[1], i.size[0], 4)[::-1, :, :3].copy()
def lighter(bm, ob, most):
    """Takes triangles off what is left of the old model until it has no more than `most`. Faces with eyes and the goose's feathers stay as they are."""
    have = sum(len(f.verts) - 2 for f in bm.faces)
    if have <= most: return bm
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o); [o.vertex_groups.new(name=g.name) for g in ob.vertex_groups]
    keep = {g.index for g in ob.vertex_groups if g.name in ('head', 'rider_head', 'beak', 'wing_2.L', 'wing_2.R')}; soft = o.vertex_groups.new(name='soft'); soft.add([v.index for v in me.vertices if not any(g.group in keep and g.weight > .05 for g in v.groups)], 1, 'REPLACE'); m = o.modifiers.new('d', 'DECIMATE'); m.vertex_group = 'soft'; m.ratio = most / have; m.use_collapse_triangulate = True; bpy.context.view_layer.update(); g = bpy.context.evaluated_depsgraph_get(); less = bpy.data.meshes.new_from_object(o.evaluated_get(g), preserve_all_data_layers=True, depsgraph=g)
    bm.free(); bm = bmesh.new(); bm.from_mesh(less); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.meshes.remove(less); return bm
def make(who):
    file, start, (X0, Y0, SIDE, CELL), gone, paint, wear = WHO[who]; bpy.ops.wm.open_mainfile(filepath=str(ART / (file + '.blend')), load_ui=False); colours = []
    named = [rgb(c) for c in (RED, CREAM, TEAL, YELLOW, PINK, NAVY, ICE, ICE2, SNOW, SHADE, ORANGE, WOOD, DARK, DARK_)]
    def cell(c):
        near = min(named, key=lambda q: np.abs(q - c).max()); c = near if np.abs(near - c).max() < .07 else c      # brush.py varies every face a little, which would look like patches here
        for i, k in enumerate(colours):
            if np.abs(k - c).max() < .085: return i
        if len(colours) == SIDE * SIDE: return int(np.argmin([np.abs(k - c).max() for k in colours]))
        colours.append(np.array(c)); return len(colours) - 1
    pics = {i.name: i for i in bpy.data.images if '-color' in i.name}; main = next(i for n, i in pics.items() if n.replace('.png', '').endswith('color')); old = read(main); size = old.shape[0]; tris = []; body = np.zeros(old.shape[:2], bool)
    for ob in sorted((o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(start + '_LOD')), key=lambda o: o.name):
        k = int(ob.name[-1]); me = ob.data; rig = ob.parent; names = [g.name for g in ob.vertex_groups]; bm = bmesh.new(); bm.from_mesh(me); D = bm.verts.layers.deform.active; U = bm.loops.layers.uv.active; bad = []; T = ob.matrix_world
        for f in bm.faces:
            w = {}
            for v in f.verts:
                for g, x in v[D].items(): w[names[g]] = w.get(names[g], 0) + x
            u = sum((l[U].uv for l in f.loops), mathutils.Vector((0, 0))) / len(f.loops); q = old[min(size - 1, max(0, int((1 - u.y) * size))), min(size - 1, max(0, int(u.x * size)))]; b = max(w, key=w.get); c = T @ f.calc_center_median()
            if gone(b, c, q): bad.append(f); continue
            if who == 'small':       # what still shows of him is part of the costume
                col = CREAM if b == 'body' and c.y < -.05 else NAVY if b == 'body' or b.startswith(('leg', 'arm')) and not (q[0] > .85 and q.min() > .6 or q[0] > .85 and q[1] < .62 and q[2] < .3) else None
                if col: i = cell(rgb(col)); [setattr(l[U], 'uv', ((X0 + (i % SIDE + .5) * CELL) / size, 1 - (Y0 + (i // SIDE + .5) * CELL) / size)) for l in f.loops]
        bmesh.ops.delete(bm, geom=bad, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        limit = LIMIT.get(who, {}).get(k); Batch.plain = bool(limit); new = wear(k)
        if limit: bm = lighter(bm, ob, limit - sum(len(f) - 2 for _, b in new for f in b.f)); D = bm.verts.layers.deform.active; U = bm.loops.layers.uv.active
        inv = T.inverted()
        for bone, b in new:
            vs = []
            for p in b.v:
                v = bm.verts.new(inv @ p); vs.append(v)
                for g, x in bone(p).items():
                    if x > 0: v[D][ob.vertex_groups[g].index] = x
            for f, c, sm in zip(b.f, b.c, b.sm):
                try: F = bm.faces.new([vs[i] for i in f])
                except ValueError: continue
                F.smooth = sm; i = cell(np.mean(c, 0))
                for l in F.loops: l[U].uv = ((X0 + (i % SIDE + .5) * CELL) / size, 1 - (Y0 + (i // SIDE + .5) * CELL) / size)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); 
        if me.has_custom_normals: bpy.context.view_layer.objects.active = ob; bm.to_mesh(me); [me.attributes.remove(a) for a in list(me.attributes) if a.name == 'custom_normal']
        else: bm.to_mesh(me)
        bm.free(); me.validate(); me.update(); tris.append(sum(len(p.vertices) - 2 for p in me.polygons))
    import os
    for n, i in pics.items():
        a = read(i); h, s, v = hsv(a); on = np.ones(a.shape[:2], bool); tag = n.replace('.png', '')[-2:]; tag = tag if tag[0] == '-' else ''
        if paint: paint(a, h, s, v, on)
        if who == 'breaker': sign(a)
        if who == 'small' and tag == '-c': real_penguin(a, h, s, v)
        for j, c in enumerate(colours):
            if who == 'small' and tag == '-b': c = {NAVY: rgb('6b3fc4')}.get(next((q for q in (NAVY,) if np.abs(rgb(q) - c).max() < .09), None), c)      # the second one's costume was the last in the shop
            x, y = X0 + j % SIDE * CELL, Y0 + j // SIDE * CELL; a[y:y + CELL, x:x + CELL] = np.clip(c, 0, 1)
        new = f'{start}-ski-color{tag}'; path = str(OUT / f'{new}.png') if tag else str(HERE / 'maps' / f'{new}.png'); os.makedirs(HERE / 'maps', exist_ok=True); Image.fromarray((a * 255 + .5).astype('u1')).save(path)
        q = bpy.data.images.load(path); q.pack(); q.name = new; i.user_remap(q); bpy.data.images.remove(i)
    path = str(OUT / f'{start}-ski.blend'); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=path, compress=True); print('SKI', start, tris, len(colours), 'of', SIDE * SIDE, 'colours', flush=True)


def sign(a):
    """The hotel's sign gets the rule he's here to break. Its red field is the one big red rectangle that breaker_paint hasn't touched."""
def real_penguin(a, h, s, v):
    """Third picture: skin, ears and nose are a penguin's own. He's the only one who isn't wearing a costume."""
    skin = (h > .02) & (h < .125) & (s > .25) & (s < .78) & (v > .33); dye(a, skin, '18233c', '34507c'); nose = ((h < .02) | (h > .96)) & (s > .45) & (v > .6); dye(a, nose, 'e8720c', 'ffa032')


if __name__ == '__main__':
    for who in sys.argv[1:] or WHO: make(who)
