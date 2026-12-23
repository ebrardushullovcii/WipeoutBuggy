"""The surfer family: one head used by everybody, and the small surfer."""
from kit import *

VIOLET, YELLOW, INK = '7b2fd0', 'ffc21c', '2a1238'
# skin, blush/ears/nose, hair, hair root, brow
LOOKS = {
    'a': ('fdb27a', 'f4805c', '7a3b1c', '4d2314', '5a2a16'),
    'b': ('8a4a2a', '9c4a32', '2b1a2b', '1c111f', '20131f'),
    'k': ('f2a467', 'e8694a', '5b3524', '3a2018', '3f2217'),
    'c': ('d98a50', 'd2653f', 'e8501f', 'ab2f14', '8d2a12'),
}


def skins(look, face='face-grin', eye='eye', prefix=''):
    s, b, h, r, w = LOOKS[look]; t = prefix + look + ' '
    return dict(face=Paint(t + 'face ' + face, s, .5, art=face, wear=0), skin=Paint(t + 'skin', s, .5, wear=0), pink=Paint(t + 'blush', b, .45, wear=0), hair=Paint(t + 'hair', h, .4, wear=.25), root=Paint(t + 'roots', r, .5, wear=0), brow=Paint(t + 'brow', w, .5, wear=0),
                eye=Paint(t + 'eye ' + eye, 'fff8e9', .24, art=eye, wear=0, grain=.1, ao=.35), dizzy=Paint(t + 'dizzy', 'fff8e9', .4, art='dizzy', wear=0, grain=0, ao=0))


def planar(c, R, rx, rz):
    """Art coordinate seen from straight in front of a part."""
    c = V(c); Q = R.transposed()
    def f(p, u, face): q = Q @ (V(p) - c); return (.5 + .5 * q.x / rx, .5 + .5 * q.z / rz)
    return f


def head(m, P, a=.235, h=.47, M=None, hair='sprout', n=18, eyes=(1, 1), eye_z=.5, eye_r=.33, brow=((.12, .73), (.42, .80), (.72, .72)), brow_r=.075, nose=.17, ears=True, dizzy=None, gaze=0, wide=1, seg=1):
    """Local space: chin at z 0, looking along -Y. a = half width, h = height."""
    M0 = m.M; m.M = M0 @ (M or Matrix()); b0 = m.bone; tx = m.tx
    prof = [(0, .42, .5, -.02), (.06, .7, .76, -.03), (.17, .94, .94, -.03), (.32, 1.03, 1, -.01), (.5, 1, 1, 0), (.68, .97, .98, 0), (.84, .8, .85, .01), (.95, .45, .52, .02), (1, 0, 0, .02)]
    m.tx = tx * 1.7; m.loft([((0, a * dy, h * t), X * a * rx * wide, Y * a * .9 * ry) for t, rx, ry, dy in prof], P['face'], n, cap=1, vs=[p[0] for p in prof], k=.95)
    p = lambda x, y, z: V((a * x, a * y, h * z))
    for s in (1, -1):
        R = Matrix.Rotation(.33 * s, 3, 'Z'); k = eyes[0 if s > 0 else 1]; r = (a * eye_r, a * .17, a * eye_r * 1.18 * k); c = p(.4 * s, -.79, eye_z); m.tx = tx * 2.4
        m.ball(c, r, P['eye'], 12 if seg else 10, 7 if seg else 6, R, art=planar(c, R, r[0], r[2])); m.tx = tx
        m.tube([p(x * s, -.93 - .06 * (1 - abs(x - .42) * 2) + (.24 if x > .6 else 0), z + (0 if s > 0 else .0)) for x, z in brow], [a * brow_r * .8, a * brow_r * 1.25, a * brow_r * .5], P['brow'], 6, axis=Z, sub=2 if seg else 0)
        if ears: m.ball(p(1.0 * s, .02, .44), (a * .13, a * .2, a * .27), P['pink'], 8, 5, Matrix.Rotation(-.25 * s, 3, 'Z'))
        if dizzy:       # spiral discs wait inside the eyes until the dizzy bone pushes them out
            m.bone = dizzy; m.plate([(r[0] * .98 * cos(tau * i / 10), r[2] * .98 * sin(tau * i / 10)) for i in range(10)], .004, P['dizzy'], R, c + R @ V((0, a * .02, 0)), puff=a * .1); m.bone = b0
    m.ball(p(0, -.95, .41), (a * nose, a * nose * 1.05, a * nose * .85), P['pink'], 8, 6)
    if hair == 'sprout': sprout(m, P, p, a, h, seg)
    elif callable(hair): hair(m, P, p, a, h)
    m.M = M0; m.tx = tx


def sprout(m, P, p, a, h, seg=1):
    """Pineapple hair: a cap, a tie and three leaves of hair on top."""
    m.ball(p(0, .1, .7), (a * 1.06, a * .96, h * .37), P['root'], 14 if seg else 12, 6 if seg else 5, rot(-14))
    for x, w, d in ((-.5, .3, -.2), (0, .36, .14), (.52, .3, -.16)): m.tube([p(x * .55, -.2, 1.0), p(x * .95, -.72, .93), p(x * 1.25 + d * .4, -.95, .82)], [(a * w, a * .16), (a * w * 1.05, a * .15), (a * .02, a * .02)], P['hair'], 6, axis=X)
    m.lathe(p(0, .1, 1.0), (0, .1, 1), [(-.02, a * .2), (.0, a * .27), (a * .16, a * .27), (a * .2, a * .18)], P['tie'], 8)
    for ang, l in ((0, .95), (2.2, .8), (-2.2, .86)):
        d = V((sin(ang), -cos(ang) * .8, 0)); b = p(0, .1, 1.06); m.tube([b, b + (d * .34 + Z * .5 * l) * a, b + (d * .95 + Z * .72 * l) * a], [a * .17, a * .27, a * .01], P['hair'], 6)


def small_paint(look='a'):
    P = skins(look); P.update(tie=Paint('tie', YELLOW, .5, wear=0), shorts=Paint('shorts', VIOLET, .7, art='shorts-small', wear=0), trim=Paint('trim', YELLOW, .6, wear=0), sole=Paint('sole', INK, .6, wear=0), strap=Paint('strap', YELLOW, .5, wear=0), floaty=Paint('floaty', 'ff8a1c', .25, art='floaty', wear=0),
             deck=Paint('board', YELLOW, .3, art='board-small', wear=.5), fin=Paint('fin', VIOLET, .4, wear=.3)); return P


SMALL_BONES = {'root': ((0, 0, 0), (0, 0, .15), None), 'body': ((0, 0, .25), (0, 0, .44), 'root'), 'head': ((0, 0, .44), (0, 0, .9), 'body'), 'dizzy': ((0, -.19, .68), (0, -.29, .68), 'head'),
               'arm.L': ((.1, 0, .41), (.2, 0, 1.08), 'body'), 'arm.R': ((-.1, 0, .41), (-.2, 0, 1.08), 'body'), 'leg.L': ((.075, 0, .26), (.085, 0, .06), 'body'), 'leg.R': ((-.075, 0, .26), (-.085, 0, .06), 'body'), 'board': ((0, 0, 1.13), (0, -.3, 1.13), 'root')}


def foot(m, P, c, s, k=1, n=10):
    """Big flat foot on a flip-flop. c is the ankle on the ground."""
    R = Matrix.Rotation(.2 * s, 3, 'Z'); q = lambda x, y, z: V(c) + (R @ V((x * s, y, z))) * k
    m.loft([(q(0, -.05, z), R @ X * w * k, R @ Y * l * k) for z, w, l in ((0, .066, .118), (.02, .072, .125), (.026, .064, .116))], P['sole'], n, k=.8, cap=3)
    m.ball(q(0, -.04, .058), (.056 * k, .1 * k, .044 * k), P['skin'], n, 5, R, .85); m.tube([q(-.058, -.055, .03), q(0, -.075, .108), q(.058, -.055, .03)], (.03 * k, .012 * k), P['strap'], 5, axis=R @ Y)


def small(look='a'):
    m = Mesh(); P = small_paint(look)
    m.part = 'body'; m.bone = 'body'
    m.body([(.33, .118, .1), (.4, .112, .092), (.46, .075, .07)], P['skin'], 10, cap=0)
    m.body([(.2, .1, .09), (.245, .142, .122), (.3, .138, .118), (.35, .122, .105)], P['shorts'], 12, cap=1, vs=[.22, .4, .75, 1])
    for s, t in ((1, '.L'), (-1, '.R')):
        m.part = 'legs'; m.bone = 'leg' + t; h = V((s * .075, 0, .25)); m.tube([h, (s * .084, -.004, .14)], [.076, .086], P['shorts'], 8, cap=2, art=lambda p, u, f: (u, .12)); m.tube([(s * .08, 0, .18), (s * .086, 0, .07)], [.058, .054], P['skin'], 7, cap=0)
        foot(m, P, (s * .088, -.005, 0), s, 1.12, 9)
        m.part = 'arms'; m.bone = 'arm' + t
        m.tube([(s * .085, 0, .405), (s * .2, .012, .47), (s * .335, .01, .68), (s * .29, -.005, .93), (s * .21, -.01, 1.06)], [.056, .06, .054, .05, .052], P['skin'], 7)
        d = V((-.02 * s, 0, .2)).normalized(); c = V((s * .345, .008, .7)); m.tube([c + V((s * .08 * cos(q), .08 * sin(q), 0)) for q in [tau * i / 8 for i in range(8)]], (.062, .05), P['floaty'], 6, axis=Z, closed=True)
        m.ball((s * .2, -.01, 1.085), (.066, .074, .052), P['skin'], 7, 5)
    m.part = 'head'; m.bone = 'head'; head(m, P, M=at((0, 0, .435)), dizzy='dizzy', seg=0, n=16, brow_r=.09)
    m.part = 'board'; m.bone = 'board'
    prof = [(-.62, .02), (-.57, .085), (-.42, .15), (-.18, .188), (.1, .19), (.32, .165), (.5, .1), (.55, .05)]
    m.loft([((0, y, 1.135 + .1 * (max(0, -y - .1) / .5) ** 2), X * w, Z * (.024 if i not in (0, 7) else .012)) for i, (y, w) in enumerate(prof)], P['deck'], 10, k=.8, art=lambda p, u, f: (.25 + .25 * p[0] / .19 + (.5 if .25 < f < .75 else 0), (.56 - p[1]) / 1.18))
    m.plate([(-.09, 0), (.07, 0), (.1, .12), (.05, .13)], .02, P['fin'], rot(0, 0, 90), (0, .43, 1.155))
    return m


# ---------------------------------------------------------------- small surfer clips
SHOULDER = V((0, 0, .41))


SOLES = [(x, y, 0) for x in (.02, .17) for y in (-.19, .08)]


def small_pose(body=(0, 0, 0), off=(0, 0, 0), head_=(0, 0, 0), arms=0, spread=0, legs=(0, 0), splay=0, dizzy=0, board=None, turn=0, slide=0, ground=True):
    """arms: degrees forward from overhead. The board goes with the hands (turn and slide move it in their grip)
    unless board = (offset, x, y, z). ground lifts the kid until no foot is under the floor."""
    def make(z):
        p = Pose(SMALL_BONES); p.set('body', *body, off=(off[0], off[1], off[2] + z)); p.set('head', *head_); p.set('dizzy', off=(0, -.05 * dizzy, 0))
        for s, t in ((1, '.L'), (-1, '.R')): p.set('arm' + t, arms, spread * s, 0); p.set('leg' + t, legs[0 if s > 0 else 1], -splay * s, 0)
        return p
    p = make(0)
    if ground: p = make(max(0, -min((p.world('leg' + t) @ V((x * s, y, z))).z for s, t in ((1, '.L'), (-1, '.R')) for x, y, z in SOLES)))
    if board is None: h = V(SMALL_BONES['board'][0]); p.L['board'] = p.world('body') @ Matrix.Translation(SHOULDER) @ rot(arms).to_4x4() @ Matrix.Translation(h - SHOULDER) @ rot(turn).to_4x4() @ Matrix.Translation(V((0, -slide, 0)) - h)
    else: o, *r = board; p.set('board', *r, off=o)
    return p


def small_clips(arm):
    def run(f):      # 10 frames, 1.6 m
        t = tau * f / 10; up = abs(sin(t)); return small_pose((9 + 3 * sin(2 * t), 5 * sin(t), 9 * cos(t)), (0, 0, .015 + .085 * up), (-6 - 4 * sin(2 * t + .9), -7 * sin(t), -9 * cos(t)), 6 + 5 * sin(2 * t + .6), 2 * sin(t), (58 * cos(t), -58 * cos(t)), 5)
    clip(arm, 'Run', 10, True, run)
    def attack(f):   # board as a giant fly swatter, slaps the floor on frame 13
        a = track(f, (0, 6), (8, -30, 'out'), (12, 92, 'in'), (15, 80, 'out'), (18, 90, 'in'), (28, 6)); b = track(f, (0, 8), (8, -14, 'out'), (12, 32, 'in'), (18, 30), (28, 8)); z = track(f, (0, 0), (8, .22, 'out'), (12, 0, 'in'), (28, 0)); g = track(f, (0, 0), (7, .25), (12, 1, 'in'), (19, 1), (27, 0))
        return small_pose((b, 0, 0), (0, -track(f, (0, 0), (12, .16), (28, 0)), z), (track(f, (0, -4), (8, 14), (12, -24), (28, -4)), 0, 0), a, 0, (track(f, (0, 0), (8, -30), (12, 26), (28, 0)), track(f, (0, 0), (8, -38), (12, -34), (28, 0))), 8, turn=-118 * g, slide=.42 * g)
    clip(arm, 'Attack', 28, False, attack, {12: 'HIT'})
    def hit(f):
        k = track(f, (0, 0), (3, 1, 'out'), (12, 0)); return small_pose((8 - 34 * k, 0, 16 * k), (0, .1 * k, .01 + .1 * k), (-4 - 24 * k, 12 * k, 0), 6 - 30 * k, 14 * k, (25 - 70 * k, -25 - 20 * k), 5 + 18 * k, 1 if 1 < f < 9 else 0)
    clip(arm, 'Hit', 12, False, hit)
    def tumble(f): t = 360 * f / 14; q = tau * f / 14; c = V((0, 0, .45)); o = c - rot(-t) @ c; return small_pose((-t, 0, 0), (0, o.y, o.z + .3), (10 * sin(2 * q), 0, 0), -14 + 22 * sin(2 * q), 24, (50 * sin(2 * q), -50 * sin(2 * q)), 22, ground=False)
    clip(arm, 'Tumble', 14, True, tumble)
    def wipeout(f):  # pops up, lands on its bum, its own board bonks it, over it goes
        x = track(f, (0, 8), (13, -350, 'l'), (15, -354), (24, -352), (26, -346), (33, -444, 'in'), (36, -436), (39, -446), (48, -446)); z = track(f, (0, 0), (7, .85, 'out'), (14, -.135, 'in'), (17, -.09), (20, -.135), (25, -.15), (28, -.12), (33, .02), (36, .06), (39, .02)); y = track(f, (0, 0), (14, .05), (26, .05), (33, .16))
        sit = ease((f - 8) / 5); fl = ease((f - 27) / 6); tw = sin(f * 1.6) * 14 * fl; sway = 13 * sin((f - 14) * .55) * (1 if 14 < f < 26 else 0)
        bz = track(f, (0, 0), (10, 1.25, 'out'), (25, -.10, 'in'), (28, .06, 'out'), (31, -.1, 'in'), (36, -.98, 'in'), (39, -.93), (42, -1.0)); by = track(f, (0, 0), (25, 0), (31, .1), (37, -.5)); br = track(f, (0, 0), (25, 720, 'l'), (30, 742), (37, 726), (42, 720)); roll = track(f, (25, 0), (30, 12), (37, -10), (42, -3))
        arms = track(f, (0, 0), (12, 60), (15, 95), (18, 78), (24, 82), (27, 40), (33, 10)); p = small_pose((x, sway * .5, 0), (0, y, z), (track(f, (24, 0), (26, 20, 'in'), (30, 0), (40, -10)), sway * 1.6, 0), arms, 24 + 34 * sit, (lerp(20, -84, sit) + 30 * fl + tw, lerp(-20, -84, sit) + 30 * fl - tw), 6 + 12 * sit, 1 if f > 13 else 0, (V((0, by, bz)), br, roll, 0), ground=False); return p
    clip(arm, 'Wipeout', 48, False, wipeout, {14: 'LAND', 25: 'BONK'})


def small_look(look):
    """Recolour the paint for another kid, keeping shapes and UVs."""
    def f():
        for k, c in zip(('face face-grin', 'blush', 'hair', 'roots', 'brow'), LOOKS[look]): bpy.data.materials['a ' + k].node_tree.nodes['BASE'].outputs[0].default_value = rgb(c)
        bpy.data.materials['a skin'].node_tree.nodes['BASE'].outputs[0].default_value = rgb(LOOKS[look][0])
        for n, c, art in {'b': (('floaty', 'ff8a1c', 0), ), 'c': ()}[look]: bpy.data.materials[n].node_tree.nodes['BASE'].outputs[0].default_value = rgb(c)
    return f


ENEMY = dict(name='small-surfer', bones=SMALL_BONES, build=small, clips=small_clips, size=1024, lods=(900, 300), looks={'b': small_look('b'), 'c': small_look('c')}, opens='Run')
