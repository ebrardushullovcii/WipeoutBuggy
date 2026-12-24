"""What the five cars share: paint, wheels, the driver's place and lettering. The modelling kit is the dragster's.

One unit is a metre, Z is up, the car faces -Y, the origin is on the ground between the axles. +X is the car's left.
Every car is one material. Only the wheels and two or three funny parts are pieces of their own, so it costs the game few draw orders.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(1, os.path.join(HERE, '..', '..', 'dragster', 'source'))
import kit
from kit import *
ROOT = kit.ROOT = os.path.dirname(HERE); ART = os.path.dirname(ROOT); kit.MAPS = os.path.join(HERE, 'maps'); WORK = os.path.join(ROOT, 'work'); os.makedirs(WORK, exist_ok=True)
PILOT = V((-.299, 0, 0))          # where the drivers sit in the buggy, and so in their own files
WHEEL = V((-.299, -.092, 1.133))  # middle of the steering wheel they hold, and the way it leans
UP = V((0, -.539, .842)); AXIS = V((0, .842, .539))
P = {}


def paint(name, color, rough=.4, metal=0, wear=.12, grain=.35, ao=.55, **k):
    P[name] = Paint(name, color, rough, metal, wear, grain=grain, ao=ao, **k); return P[name]


def done():
    """Turns every paint into its material. Call it after the last decal."""
    return {k: (v.finish() if isinstance(v, Paint) else v) for k, v in P.items()}


def m(k): return P[k].m if isinstance(P[k], Paint) else P[k]


def decal(name, image, loc, right, up, w, h, depth=.6, facing=.25):
    """Prints a picture from maps on everything painted with that paint. loc is its middle."""
    P[name].decal(image, projector(image + '%d' % len(bpy.data.objects), loc, right, up, w, h, depth), facing)


def driver_place(C, seat, trim, rim, hub, dash=True, dial=None):
    """Seat, steering wheel and a small dash, clear of all drivers in both of their clips. C is how far the buggy's place is moved."""
    C = V(C); at = lambda x, y, z: tuple(C + PILOT + V((x, y, z))); b = Mesh()
    s = solid('seat', [('+', rbox(at(0, .02, .745), (.27, .27, .055), .05), 0), ('+', rbox(at(0, .262, 1.02), (.25, .065, .30), .06, (-.10, 0, 0)), .05), ('+', cone(at(-.25, -.18, .775), at(-.25, .22, .80), .045, .06), .04), ('+', cone(at(.25, -.18, .775), at(.25, .22, .80), .045, .06), .04)], 1500, m(seat), .022)
    for x in (-.12, 0, .12): b.tube([at(x, .205, .80), at(x, .197, 1.02), at(x, .180, 1.26)], .012, m(trim), 6)
    w = C + WHEEL; u = X; v = UP
    b.tube([w + (u * cos(tau * i / 24) + v * sin(tau * i / 24)) * .191 for i in range(24)], .0185, m(rim), 8, closed=True)
    for a in (90, 210, 330): q = radians(a); b.tube([w + AXIS * -.03, w + (u * cos(q) + v * sin(q)) * .185], .013, m(hub), 6)
    b.lathe(w - AXIS * .045, AXIS, [(0, .045), (.03, .052), (.045, .034)], m(hub), 12); b.tube([w - AXIS * .04, w - AXIS * .40], .024, m(hub), 8)
    out = [s, b.build('wheel')]
    if dash:
        d = Mesh(); q = C + PILOT + V((0, -.50, .93)); d.box(q, (.30, .055, .085), m(trim), .03, (-.35, 0, 0))
        for x, r in ((-.13, .052), (.13, .052), (0, .04)): d.lathe(q + V((x, .045, .055)), V((0, .80, .60)), [(-.02, r + .012), (.012, r + .012), (.016, r)], m(hub), 14); d.lathe(q + V((x, .057, .063)), V((0, .80, .60)), [(0, r - .004), (.004, r - .004)], m(dial or rim), 14)
        out.append(d.build('dash'))
    return out


def tire(b, R, W, tread, side, rim, hub, lugs=14, lug=.035, round_=.30, white=None):
    """A chunky wheel around the X axis at the origin. +X is its outer side."""
    r0 = R * .60; w = W; k = R * round_
    b.lathe((0, 0, 0), X, [(-w * .80, r0), (-w, r0 + (R - r0) * .35), (-w, R - k * .8), (-w * .78, R - k * .15), (-w * .5, R - lug), (w * .5, R - lug), (w * .78, R - k * .15), (w, R - k * .8), (w, r0 + (R - r0) * .35), (w * .80, r0)], m(side), 36, False)
    if white: b.lathe((0, 0, 0), X, [(w * .98, r0 + (R - r0) * .30), (w * 1.015, r0 + (R - r0) * .32), (w * 1.015, r0 + (R - r0) * .58), (w * .98, r0 + (R - r0) * .60)], m(white), 36, False)
    for i in range(lugs):
        a = tau * i / lugs; d = V((0, cos(a), sin(a))); e = V((0, -sin(a), cos(a)))
        for sd in (-1, 1):
            t = a + sd * .11; d = V((0, cos(t), sin(t))); e = V((0, -sin(t), cos(t))); c = d * (R - lug * .55) + X * sd * w * .42; Q = Matrix((X, e, d)).transposed()
            b.box(c, (w * .46, R * tau / lugs * .30, lug * .62), m(tread), lug * .4, Q @ Matrix.Rotation(sd * .30, 3, 'Z'))
    b.lathe((0, 0, 0), X, [(-w * .82, r0 * 1.01), (-w * .3, r0 * .92), (w * .35, r0 * .92), (w * .72, r0 * .98), (w * .86, r0 * 1.03), (w * .86, r0 * .94), (w * .60, r0 * .80)], m(rim), 32, False)
    b.lathe((0, 0, 0), X, [(-w * .60, 0), (-w * .60, r0 * .93)], m(rim), 20, False)


def left_of(me, name):
    """The wheel for the other side: turned around, so its outer side faces -X."""
    g = me.copy(); g.name = name; g.transform(Matrix.Rotation(pi, 4, 'Z')); return g


def put(name, me, at): q = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(q); q.location = at; return q


def wheels(front, rear, F, R):
    """Four wheels from one or two. F and R are (x, y, radius). FL and RL are at -X, like in the buggy's files."""
    O = {}
    for e, w, (x, y, r) in (('F', front, F), ('R', rear, R)):
        me = w.data; other = bpy.data.meshes.get(me.name + '_left') or left_of(me, me.name + '_left')
        O['Wheel_%sR' % e] = put('Wheel_%sR' % e, me, (x, y, r)); O['Wheel_%sL' % e] = put('Wheel_%sL' % e, other, (-x, y, r))
    for w in {front.name, rear.name}: bpy.data.objects.remove(bpy.data.objects[w])
    return O


def ring(c, u, v, r, n=24): return [V(c) + V(u) * r * cos(tau * i / n) + V(v) * r * sin(tau * i / n) for i in range(n)]
