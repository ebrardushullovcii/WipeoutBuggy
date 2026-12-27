"""Who else is on board UNSINKABLE 7: python build.py  (Blender 5.3 as a Python module). Writes ../company.blend and ../company.glb.

One unit is one metre, Z is up, the front is -Y. Every model hangs on an empty with its name. Whatever moves is an object of its own with its clips, so there are no skeletons.
The colours lie on the small picture that all of the ship's own models share, ../../source/paint.py."""
import sys
from math import *
from pathlib import Path
import bpy, numpy as np
from mathutils import Euler, Matrix, Vector as V
HERE = Path(__file__).resolve().parent; SHIP = HERE.parents[2]; sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True); sys.path[:0] = [str(HERE.parents[1] / 'source'), str(SHIP / 'source')]
import ship_kit as k, paint
from ship_kit import Batch, words, lathe, white, cream, navy, teal, aqua, coral, gold, wood, dark, pink, orange
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); S = bpy.context.scene; S.render.fps = 30; C = bpy.data.collections.new('Company'); S.collection.children.link(C); TOYS = paint.look('Ship_Paint')
ink, black, red, skins = '1d1712', '232a3d', 'e0263c', ('f0b98a', 'c98352', '8a5230', 'ffd2ab'); hairs = ('4a2a18', 'e8c15a', 'c9c4ba', '1d1712', 'b4431f'); LINES = {}


def empty(name, up=None, at=(0, 0, 0), yaw=0.):
    o = bpy.data.objects.new(name, None); C.objects.link(o); o.parent = up; o.location = at; o.rotation_euler = (0, 0, yaw); return o
def mesh(name, b, up, at=(0, 0, 0), rot=(0, 0, 0)):
    me = k.mesh(name, b.v, b.f, b.c, TOYS, b.sm); o = bpy.data.objects.new(name, me); C.objects.link(o); o.parent = up; o.location = at; o.rotation_euler = rot
    bm = __import__('bmesh').new(); bm.from_mesh(me); __import__('bmesh').ops.triangulate(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); paint.wear(me, [TOYS]); top = up
    while top.parent: top = top.parent
    LINES[top.name] = LINES.get(top.name, 0) + len(me.polygons); return o


def clip(root, name, n, pose, step=4):
    """pose(t) with t from 0 to 1: for every moving object how far it goes and how far it turns, on top of where it stands. Whoever isn't named stands still."""
    all_ = [o for o in root.children_recursive if o.get('moves')]; home = {o: (o.location.copy(), o.rotation_euler.copy()) for o in all_}
    for o in all_: o.animation_data_create(); o.animation_data.action = bpy.data.actions.new(f'{name}|{o.name}')
    for f in sorted({*range(0, n, step), n}):
        P = pose(f / n)
        for o in all_:
            go, turn = P.get(o, ((0, 0, 0), (0, 0, 0))); l, r = home[o]; o.location = l + V(go); o.rotation_euler = (r.to_matrix() @ Euler(turn).to_matrix()).to_euler('XYZ', r); o.keyframe_insert('location', frame=f + 1); o.keyframe_insert('rotation_euler', frame=f + 1)
    for o in all_: a = o.animation_data; act = a.action; a.action = None; t = a.nla_tracks.new(); t.name = name; q = t.strips.new(name, 1, act); q.name = name; t.mute = True; o.location, o.rotation_euler = home[o]
def moving(*o):
    for q in o: q['moves'] = 1
    return o


# ---------------------------------------------------------------- people, with big heads like the surfers'
def head(b, skin, hair=None, hat=None, happy=1, closed=False):
    """Its origin is the neck."""
    b.ball((0, 0, .27), (.27, .25, .29), skin, 12, 8); b.ball((0, -.25, .23), (.055, .07, .05), k.mix(skin, 'd0402a', .25), 7, 4)
    for s in (1, -1):
        b.ball((s * .27, .01, .25), (.04, .06, .08), skin, 6, 4)
        if closed: b.pole((s * .055, -.246, .32), (s * .155, -.216, .32), .012, ink, n=5)
        else: b.ball((s * .105, -.205, .33), (.068, .05, .078), 'ffffff', 8, 5); b.ball((s * .10, -.250, .33), (.030, .016, .040), ink, 7, 4)
        b.pole((s * .04, -.25, .435), (s * .17, -.215, .45), .018, hair or ink, n=5)
    m = [V((x, -.235 + .25 * x * x * 4, (.115 if happy > 0 else .15) + happy * 6.5 * x * x)) for x in np.linspace(-.09, .09, 6)]
    for p, q in zip(m, m[1:]): b.pole(p, q, .016, '7a1f1a', n=5)
    if hair: b.rows([[V((r * .295 * cos(a), r * .275 * sin(a) + .02, .27 + z)) for a in np.linspace(-.25, pi + .25, 11)] for r, z in ((.98, -.10), (1.04, .10), (.88, .24))], hair, True); b.ball((0, .015, .47), (.265, .25, .12), hair, 11, 5)
    if hat: hat(b)
def body(b, top, legs, skin, shoes=black, sit=False, wide=1., coat=None):
    """From the feet to the shoulders at 1.22. Sitting, the hips are at .48 and the feet in front."""
    h = .48 if sit else .74; up = 1.22 - .74 + h
    for s in (1, -1):
        if sit: b.pole((s * .12, 0, h), (s * .14, -.42, h + .02), .10, legs, .085, 8); b.pole((s * .14, -.42, h + .02), (s * .14, -.44, .08), .085, legs, .07, 8); b.ball((s * .14, -.50, .06), (.08, .15, .07), shoes, 8, 4)
        else: b.pole((s * .12, 0, h + .04), (s * .13, 0, .08), .10, legs, .08, 8); b.ball((s * .13, -.05, .06), (.085, .16, .07), shoes, 8, 4)
    lathe(b, [(0, h - .08), (.20 * wide, h - .06), (.25 * wide, h + .10), (.24 * wide, h + .28), (.21, up + .02), (.10, up + .10), (.07, up + .12)], 12, [legs, legs, top, top, top, top, skin])
    if coat: lathe(b, [(.30, h - .32), (.27 * wide, h + .10)], 12, coat)
    return up + .10
def arm(b, sleeve, skin, elbow, hand, r=.066):
    """From the shoulder at the origin."""
    b.ball((0, 0, 0), r * 1.25, sleeve, 8, 5); b.pole((0, 0, 0), elbow, r, sleeve, r * .9, 8); b.ball(elbow, r * .92, sleeve, 7, 4); b.pole(elbow, hand, r * .9, sleeve, r * .75, 8); b.ball(hand, r * 1.05, skin, 8, 5)
def person(up, name, at, yaw, skin, hair, top, legs, sit=False, arms=None, hat=None, more=None, face={}, **o):
    """An empty that sways, with a head and two arms that move by themselves. arms: elbow and hand of the right and the left arm, seen from the shoulder; hold(b) puts something in a hand."""
    p = empty(f'{name}', up, at, yaw); b = Batch(); neck = body(b, top, legs, skin, sit=sit, **o); more and more(b); mesh(f'{name} body', b, p); b = Batch(); head(b, skin, hair, hat, **face); h = mesh(f'{name} head', b, p, (0, 0, neck)); A = []
    for s, (e, q, hold) in zip((-1, 1), arms): b = Batch(); arm(b, top, skin, e, q); hold and hold(b, V(q)); A.append(mesh(f'{name} arm{s}', b, p, (s * .25, 0, neck - .12)))
    moving(p, h, *A); return p, h, *A


# ---------------------------------------------------------------- the quartet on its lifeboat
def fiddle(b, at, along, front, size):
    """at: the middle of its belly. along: to the scroll. front: where the strings are."""
    a, f = V(along).normalized(), V(front).normalized(); s = a.cross(f); T = Matrix((s, f, a)).transposed(); q = lambda x, y, z: V(at) + T @ (V((x, y, z)) * size); old = b.sheet; W = 'a2461c'
    for z, r in ((-.17, .21), (.10, .165)): b.rows([[q(r * c * cos(t), y, z + r * .92 * c * sin(t)) for t in np.linspace(0, tau, 13)[:-1]] for c, y in ((.8, -.07), (1, -.05), (1, .04), (.8, .06))], W, True, True, True)
    b.pole(q(0, .03, .15), q(0, .05, .62), .030 * size, '3a1c10', .022 * size, 6); b.ball(q(0, .05, .66), .05 * size, '6b2c14', 6, 4)
    for x in (-.025, .025): b.pole(q(x, .085, -.22), q(x, .085, .55), .007 * size, 'fff1d6', n=4)
    b.pole(q(-.06, .08, -.12), q(.06, .08, -.12), .015 * size, cream, n=5)
def bow(b, q, way, long=.85): d = V(way).normalized(); b.pole(q - d * .1, q + d * long, .014, wood, n=5); b.pole(q - d * .06 - Z * .035, q + d * (long - .03) - Z * .02, .008, 'ffffff', n=4)
def tails(b):
    for s in (1, -1): b.ball((s * .075, -.215, 1.00), (.065, .04, .05), white, 6, 4)       # the bow tie
    for y in (.62, .80): b.box((0, -.01, y), (.50, .50, .12), orange, 0, .05)
    for s in (1, -1): b.box((s * .13, -.225, .72), (.045, .04, .34), cream, 0, .01)


Q = empty('Quartet'); b = Batch(); L = 3.9; sec = [(-L, .35, 1.25), (-L * .86, 1.05, .55), (-L * .45, 1.55, .05), (0, 1.68, -.05), (L * .45, 1.55, .05), (L * .86, 1.0, .6), (L, .3, 1.35)]; n = 13; hull = lambda x, w, lo, t, f=1.: V((x, w * f * sin(t), lo + (1.35 - lo) * (1 - cos(t))))
b.sheet = 'keep'; b.rows([[hull(x, w, lo, t) for t in np.linspace(-pi / 2, pi / 2, n)] for x, w, lo in sec], orange, True)
b.rows([[hull(x * .97, w, lo + .08, t, .94) for t in np.linspace(-pi / 2, pi / 2, n)][::-1] for x, w, lo in sec], 'd8571a', True); b.sheet = 'both'
for s in (1, -1):
    P = [V((x, s * w * .97, 1.35)) for x, w, _ in sec]; [b.pole(p, q, .09, white, n=8) for p, q in zip(P, P[1:])]
    for x in np.linspace(-L * .75, L * .75, 6): b.ball((x, s * (np.interp(x, [q[0] for q in sec], [q[1] for q in sec]) + .05), 1.12), (.32, .09, .12), coral if s else white, 7, 4)
    words(b, 'BY REQUEST: ANOTHER WALTZ', lambda u, w, s=s: (-s * u if s > 0 else u, s * (np.interp(abs(u), [0, L * .45, L * .86], [1.68, 1.55, 1.0]) * .965 + .07), .76 + w), .34, white, 5.2, .5)
b.box((0, 0, .44), (4.9, 1.7, .1), wood, 0, .02)
for x in (-2.05, -.72, .72, 2.05): b.box((x, .30, .80), (.95, .42, .1), dark, 0, .03); [b.box((x + s * .35, .30, .62), (.08, .36, .3), dark, 0, .01) for s in (1, -1)]
for x in (-2.05, -.72, .72): b.pole((x + .45, -.72, .5), (x + .45, -.72, 1.35), .03, gold, n=6); b.box((x + .45, -.70, 1.45), (.62, .04, .40), cream, Matrix.Rotation(-.35, 3, 'X'), .01); [b.box((x + .45, -.67 - .01, 1.38 + .09 * i), (.46, .05, .02), ink, Matrix.Rotation(-.35, 3, 'X'), .002) for i in range(3)]
b.box((3.05, .1, .95), (.42, .42, .10), 'b9c4cc', 0, .03); lathe(b, [(0, .50), (.20, .50), (.27, .95), (.25, .95), (.19, .6), (0, .6)], 11, 'c3ccd4', (3.0, .1, 0)); words(b, 'TIPS', lambda u, w: (3.0 + u, -.17, .75 + w), .16, red)      # a bucket, for tips and for bailing
mesh('Quartet boat', b, Q); FL = []
violin = lambda b, q: fiddle(b, V((-.10, -.30, .16)), (.45, -.9, .0), (0, 0, 1), .92); R = []
for i, (x, skin, hair) in enumerate(((-2.05, 0, 0), (-.72, 2, 3), (.72, 1, 1), (2.05, 3, 2))):
    cello = i == 3; A = [((-.17, -.12, -.20), (.04, -.46, -.18 if cello else .08), (lambda b, q: bow(b, q, (1, -.10, .06), 1.0)) if cello else (lambda b, q: bow(b, q, (.9, .25, .35)))), ((.14, -.18, -.22), (-.05, -.42, .20 if cello else .02), None if cello else violin)]
    more = (lambda b: (tails(b), fiddle(b, V((0, -.62, .52)), (0, .28, 1), (0, -1, .28), 1.75), b.pole((0, -.72, .12), (0, -.76, -.02), .02, gold, n=5))) if cello else tails
    R.append(person(Q, f'Player {i}', (x, .30, .49), (-.18, -.06, .06, .18)[i], skins[skin], hairs[hair], black, black, True, A, None, more, dict(closed=i in (1, 3))))
def play(speed, wild):
    def pose(t):
        P = {}
        for i, (p, h, r, l) in enumerate(R):
            a = tau * (t * speed[i] + i * .21); P[p] = ((0, 0, .015 * wild * abs(sin(a))), (0, .05 * wild * sin(a), 0)); P[h] = ((0, 0, 0), (.10 * wild * sin(a * 1), 0, .14 * wild * sin(a))); d = .17 * sin(a); P[r] = ((d * .9, -.0, d * .25), (0, 0, .30 * sin(a))) if i < 3 else ((d * 1.2, 0, 0), (0, 0, .26 * sin(a))); P[l] = ((0, 0, .01 * sin(a)), (0, .03 * sin(a), 0))
        return P
    return pose
clip(Q, 'Waltz', 120, play((2, 2, 1, 1), 1.)); clip(Q, 'Presto', 60, play((4, 4, 3, 3), 1.7), 2)      # when the ship leans, or when the car is near


# ---------------------------------------------------------------- the buffet, and the queue for it. Nobody in it attacks. It's a queue
b = Batch(); k.buffet(b); B = empty('Buffet'); mesh('Buffet table', b, B); ext = np.array([tuple(v) for v in b.v]); print('BUFFET', ext.min(0).round(2), ext.max(0).round(2)); b = Batch()
for x in (-1.35, 1.35): b.pole((x, 0, 0), (x, 0, 2.9), .05, gold, n=8); b.ball((x, 0, 2.95), .10, gold, 8, 5)
b.box((0, 0, 2.35), (2.9, .08, 1.0), navy, 0, .03); words(b, 'QUEUE STARTS HERE', lambda u, w: (u, -.055, 2.58 + w), .22, gold, 2.6); words(b, 'SINCE 1987', lambda u, w: (u, -.055, 2.15 + w), .26, white, 2.4); words(b, 'NO, HERE', lambda u, w: (-u, .055, 2.35 + w), .30, white, 2.4); mesh('Queue sign', b, empty('Queue_Sign'))
def plate(food):
    def hold(b, q):
        lathe(b, [(0, .02), (.13, .02), (.22, .06), (.22, .075), (.13, .04), (0, .04)], 12, [white, white, white, aqua, white, white], q + V((0, -.12, .05)))
        for i in range(food): a = i * 2.4; b.ball(q + V((.07 * cos(a), -.12 + .07 * sin(a), .13 + .045 * i)), (.07, .07, .05), (coral, gold, '7bc043', 'c9713a', pink)[i % 5], 7, 4)
    return hold
side = ((-.10, .02, -.26), (-.09, -.10, -.50), None); up_ = lambda food: ((.10, -.03, -.25), (-.06, -.36, -.22), plate(food))
def robe(b): lathe(b, [(.34, .28), (.27, .84)], 12, white); b.box((0, -.0, .86), (.53, .53, .07), 'e6e0d2', 0, .02); b.pole((-.1, -.26, 1.2), (.02, -.27, .86), .02, 'd9d2c2', n=5); b.pole((.1, -.26, 1.2), (-.02, -.27, .86), .02, 'd9d2c2', n=5)
def turban(b): b.ball((0, .03, .50), (.31, .30, .17), aqua, 12, 6); b.ball((0, .06, .66), (.17, .17, .13), white, 10, 5)
def ring(b):
    for s in (1, -1): b.pole((s * .12, 0, .84), (s * .135, 0, .44), .125, 'ff7a1f', .135, 9)
    n = 16; P = [V((.40 * cos(tau * i / n), .38 * sin(tau * i / n), .86)) for i in range(n + 1)]; [b.pole(p, q, .115, (red, white)[i // 2 % 2], n=8) for i, (p, q) in enumerate(zip(P, P[1:]))]; b.ball((0, -.62, 1.18), (.13, .15, .13), gold, 9, 6); b.pole((0, -.50, .9), (0, -.60, 1.12), .08, gold, n=8); b.ball((0, -.78, 1.15), (.06, .09, .03), orange, 7, 4)
def straw(b): lathe(b, [(.55, .43), (.30, .46), (.27, .66), (0, .70)], 14, 'f2d27a'); lathe(b, [(.31, .46), (.285, .55)], 14, coral); [b.ball((.22 + .05 * i, -.22, .54), .06, (pink, white, gold)[i], 6, 4) for i in range(3)]
def glasses(b):
    for s in (1, -1): b.ball((s * .11, -.265, .33), (.085, .03, .07), ink, 9, 5)
    b.pole((-.05, -.28, .35), (.05, -.28, .35), .014, ink, n=5)
def sock(b): b.pole((-.12, 0, .42), (-.13, 0, .30), .088, white, n=8); b.pole((.12, 0, .42), (.13, 0, .30), .088, white, n=8); b.box((0, -.30, 1.02), (.20, .13, .14), black, 0, .02); b.pole((0, -.36, 1.02), (0, -.44, 1.02), .05, '5d6675', n=8); b.pole((-.05, -.27, 1.1), (-.12, -.12, 1.3), .012, black, n=4); b.pole((.05, -.27, 1.1), (.12, -.12, 1.3), .012, black, n=4)
G = [('Robe', skins[0], None, white, skins[0], robe, turban, 0, {}), ('Ring', skins[2], hairs[3], skins[2], skins[2], ring, glasses, 3, {}), ('Hat', skins[1], hairs[4], pink, teal, None, lambda b: (straw(b), glasses(b)), 1, {}), ('Camera', skins[3], hairs[2], 'f2c230', 'e2d3b0', sock, None, 5, dict(happy=-1))]
for name, skin, hair, top, legs, more, hat, food, face in G:
    r = empty(f'Guest_{name}'); p, h, a, l = person(r, f'{name}', (0, 0, 0), 0, skin, hair, top, legs, False, [side, up_(food)], hat, more, face, wide=1.25 if name in ('Robe', 'Ring', 'Camera') else 1.05, shoes='ff8fae' if name == 'Robe' else black, coat=pink if name == 'Hat' else None)
    clip(r, 'Wait', 120, lambda t: {p: ((.02 * sin(tau * t), 0, 0), (0, .035 * sin(tau * t), 0)), h: ((0, 0, 0), (.05 * sin(tau * 2 * t), 0, .45 * sin(tau * t) * abs(sin(tau * t)))), a: ((0, 0, 0), (.10 * sin(tau * t), 0, 0)), l: ((0, 0, .01 * sin(tau * 2 * t)), (0, 0, 0))})
    clip(r, 'Step', 20, lambda t: {p: ((0, 0, .09 * abs(sin(tau * t))), (.05, .10 * sin(tau * t), 0)), h: ((0, 0, 0), (-.05, -.08 * sin(tau * t), 0)), a: ((0, 0, 0), (.35 * sin(tau * t), 0, 0)), l: ((0, 0, .02 * sin(tau * 2 * t)), (0, 0, 0))}, 2)
    clip(r, 'Mind', 24, lambda t: {p: ((0, 0, .16 * abs(sin(tau * t))), (-.12, .16 * sin(tau * t), 0)), h: ((0, 0, .02), (-.25, 0, .2 * sin(tau * t))), a: ((0, 0, 0), (-2.3 + .4 * sin(tau * 2 * t), -.3, 0)), l: ((0, 0, 0), (-.15, 0, 0))}, 2)      # the car is close: one arm up


# ---------------------------------------------------------------- two who sweep the deck in front of the ice cube, with great care
def broom(b, q): a, c = q + V((.20, .18, .62)), q + V((-.12, -.50, -.62)); b.pole(a, c, .024, wood, n=7); b.box(c, (.46, .14, .10), red, 0, .02); [b.box(c + V((x, 0, -.10)), (.055, .11, .14), gold, 0, .008) for x in np.linspace(-.19, .19, 6)]
def vest(b): b.box((0, -.0, 1.0), (.47, .47, .30), aqua, 0, .06); words(b, 'ICE', lambda u, w: (u, -.245, 1.0 + w), .13, white); words(b, 'ICE', lambda u, w: (-u, .245, 1.0 + w), .13, white)
def bobble(b): b.ball((0, .01, .47), (.29, .27, .17), red, 12, 5); lathe(b, [(.29, .36), (.30, .40), (.30, .46), (.28, .48)], 12, white, (0, .01, 0)); b.ball((0, .01, .67), .09, white, 8, 5)
W = empty('Sweeper'); p, h, r, l = person(W, 'Curler', (0, 0, 0), 0, skins[0], hairs[1], navy, 'e2d3b0', False, [((-.14, -.10, -.18), (.12, -.38, -.22), broom), ((.12, -.12, -.2), (-.20, -.40, .06), None)], bobble, vest, dict(happy=-1))
clip(W, 'Sweep', 16, lambda t: {p: ((.05 * sin(tau * t), 0, .03 * abs(sin(tau * t))), (.38, .05 * sin(tau * t), 0)), h: ((0, 0, 0), (-.20, 0, .10 * sin(tau * t))), r: ((.10 * sin(tau * 2 * t), -.10 * cos(tau * 2 * t), 0), (0, 0, .28 * sin(tau * 2 * t))), l: ((.06 * sin(tau * 2 * t), 0, 0), (0, 0, .18 * sin(tau * 2 * t)))}, 1)


# ---------------------------------------------------------------- the ice cube's umbrella. It comes down under it, and later the whole deck sees where the cube is.
# From the stern the cube is pale on a pale sky. So the stick is thick, and the olives sit right on the ice: higher up they seemed to float
b = Batch('keep'); n, foot, top = 24, V((0, 4.95, 10.6)), V((0, 9.6, 47.)); d = (top - foot).normalized(); e = d.cross(X).normalized(); f = e.cross(d); at = lambda r, a, z: top + f * r * cos(a) + e * r * sin(a) + d * z
b.pole(foot, top, .60, 'e0b670', .45, 10); prof = [(0, 1.0), (4.6, .15), (9.2, -1.9), (13.6, -5.2)]
for i in range(n):
    a0, a1 = tau * i / n, tau * (i + 1) / n; am = (a0 + a1) / 2
    for j, ((r0, z0), (r1, z1)) in enumerate(zip(prof, prof[1:])):
        c = gold if j == 1 and i % 2 else [coral, white][i // 2 % 2] if j < 2 else [coral, white][i // 2 % 2]; q = [at(r0, a0, z0), at(r1, a0, z1), at(r1, a1, z1), at(r0, a1, z0)]; q = q[1:] if r0 == 0 else q
        b.add(q, [tuple(range(len(q)))], c); b.add([v - d * .12 for v in q], [tuple(range(len(q)))[::-1]], k.mix(c, 'c98d5a', .35))
    b.pole(at(.5, a0, -.6), at(13.4, a0, -5.35), .09, 'e2b878', .05, 5)
b.sheet = 'both'; b.ball(top + d * 1.5, 1.1, red, 12, 7); b.ball(foot + d * 2.8, (1.9, 1.9, 2.1), '86a83a', 14, 8); b.ball(foot + d * 2.8 - X * 1.75, .55, red, 9, 5); b.ball(foot + d * 6.5, (1.9, 1.9, 2.1), '86a83a', 14, 8); b.ball(foot + d * 6.5 + X * 1.75, .55, red, 9, 5)
mesh('Ice umbrella', b, empty('Ice_Umbrella'))


# ---------------------------------------------------------------- the counter's flap: from 0 to 0. 8 x 10 m, its hinge in the middle, the front is -Y
b = Batch('keep'); b.sheet = 'both'; b.box((0, 0, 2.5), (8., .16, 5.), navy, 0, .03); b.sheet = 'keep'; r = empty('Counter_Flap'); full = Batch('keep'); words(full, '0', lambda u, w: (u, -.10, w), 7.6, white); half = Batch('keep')
for t in full.f:
    P = [full.v[i] for i in t]; s = [q.z for q in P]; out = []
    for (q0, a), (q1, c) in zip(zip(P, s), zip(P[1:] + P[:1], s[1:] + s[:1])):
        if a >= 0: out.append(q0)
        if a * c < 0: out.append(q0.lerp(q1, a / (a - c)))
    if len(out) > 2: half.add(out, [tuple(range(len(out)))], white); half.add([V((q.x, .10, q.z)) for q in out], [tuple(range(len(out)))[::-1]], white)
b.add(half.v, half.f, white); [b.pole((s * 4.15, 0, 0), (s * 3.9, 0, 0), .22, gold, n=8) for s in (1, -1)]; o, = moving(mesh('Flap', b, r)); clip(r, 'Fall', 36, lambda t: {o: ((0, -.12 - .1 * sin(pi * t), 0), (pi * min(1, t * 1.25) ** 2.4 - (.12 * sin(tau * 2 * (t - .8) / .4) * (1 - t) * 4 if t > .8 else 0), 0, 0))}, 1)

for name, n in LINES.items(): print(f'{name:16} {n:6} triangles')
S.frame_set(1); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=str(HERE.parent / 'company.blend'), compress=True)
for o in C.objects:
    for t in o.animation_data.nla_tracks if o.animation_data else (): t.mute = False
paint.export(str(HERE.parent / 'company.glb'), list(C.objects))
