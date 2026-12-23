"""Every clip of the tower. pose(clip, seconds) gives the local matrix of each part that moves.
A pose is a handful of numbers (STILL below). His legs are worked out from them: they always reach from the ankle to the hip, like springs."""
import json
from math import *

import bpy
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

import tower as T

X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
RIDERS = 3
OUT = [1.35, 1.62, 1.89]                                  # when each snowman jumps
FALL = .95                                                # and how long he is in the air
LAND = [V((-3.5, -9.6, 0)), V((1.2, -10.0, 0)), V((-.9, -11.8, 0))]

# body: x y z shift, then turns on X Y Z in degrees. arms: direction of the upper arm, of the lower arm, twist of the hand on X, Z
STILL = dict(at=(0, 0, 0), body=(0, 0, 0), head=(4, -3, -5), jaw=0., lid=0., brow_v=(0, 0), eye_c=(2, -8), eye_v=(-8, 0), door=0., clip=9., scarf=(0, 0), bottle=0.,
             cu=(-.62, -.10, -.78), cf=(-.30, -.92, -.34), ch=(-62, 0), vu=(.88, -.12, .16), vf=(.26, -.22, .94), vh=(0, 0), strike=0., shock=0., fog=0., arcs=1.)


def soft(u): u = max(0, min(1, u)); return u * u * (3 - 2 * u)


def keys(t, table):
    """table: (time, {what changes}) in order. Everything else keeps the value it had. Goes softly from one to the next"""
    now = dict(STILL); a, last = 0, dict(STILL)
    for at, change in table:
        new = {**last, **change}
        if t <= at: u = soft((t - a) / (at - a)) if at > a else 1; return {k: tuple(p + (q - p) * u for p, q in zip(last[k], new[k])) if isinstance(new[k], tuple) else last[k] + (new[k] - last[k]) * u for k in new}
        a, last = at, new
    return last


def bump(t, a, b): return sin(pi * (t - a) / (b - a)) ** 2 if a < t < b else 0.
def ring(t, at, speed, fade): return sin((t - at) * speed) * exp(-(t - at) * fade) if t > at else 0.
def add(p, **more): return {**p, **{k: tuple(a + b for a, b in zip(p[k], v)) if isinstance(v, tuple) else p[k] + v for k, v in more.items()}}


# ---------------------------------------------------------------- the moves
def idle(t):
    w = tau * t / 6; nod = soft((t - .6) / 1.7) * (1 - soft((t - 2.45) / .22)); up = bump(t, 2.4, 3.1); twitch = sum(ring(t, k, 38, 9) for k in (1.2, 4.1, 4.55)) * (t < 5.6)
    p = add(STILL, at=(0, 0, .07 * sin(2 * w)), body=(.5 * sin(2 * w), .7 * sin(w), 0), head=(9 * nod - 3 * up, -7 * nod + 2 * up, 2 * sin(w)), lid=.26 * up - .10 * nod, jaw=1.5 + 1.2 * sin(2 * w + 1), brow_v=(.06 * sin(3 * w), 3 * sin(2 * w)), scarf=(6 * sin(w), 5 * sin(2 * w + .7)), bottle=3 * sin(w + .5), clip=4 * abs(sin(3 * w)) + 7 * twitch)
    look = -26 * soft((t - 2.7) / .15) * (1 - soft((t - 3.6) / .15)) + 20 * soft((t - 4.4) / .15) * (1 - soft((t - 5.4) / .15))
    p['eye_v'] = (-8 + 8 * (t > 2.7) * (1 - soft((t - 3.6) / .2)), look); p['cu'] = (-.62, -.10, -.78 + .03 * sin(w)); p['vu'] = (.88, -.12, .16 + .04 * sin(2 * w)); p['vf'] = (.26 + .06 * twitch, -.22, .94); p['arcs'] = .72 + .28 * sin(9 * w) * sin(7 * w); return p


ATTACK = 4.6
def attack(t):
    """Eureka! Lightning, both eyes open, the door flies open and three snowmen jump out. Then half of him goes back to sleep"""
    high = dict(vu=(.60, -.10, .80), vf=(.10, -.06, 1.0)); wide = dict(lid=1., brow_v=(.38, 6), eye_c=(0, 0), eye_v=(0, 0))
    p = keys(t, [(.22, dict(at=(0, 0, -.45), body=(5, 0, 0), eye_v=(-34, 10), head=(-3, 4, 0), jaw=2, vu=(.95, -.25, -.10), vf=(.45, -.35, .82))), (.48, dict(at=(0, 0, .25), body=(-4, 0, 0), head=(-9, 3, 3), jaw=9, clip=24, **high)), (.55, dict(clip=2)),
        (.62, dict(at=(0, 0, .55), body=(-3, 0, 0), head=(-6, 0, 0), jaw=15, cu=(-.92, -.25, .28), cf=(-.72, -.40, .57), ch=(0, 0), bottle=-20, **high, **wide)), (1.12, dict(at=(0, 0, .5), jaw=16)),
        (1.28, dict(at=(0, 0, -.35), body=(-7, 0, 0), head=(4, 0, 0), door=70, jaw=10, bottle=16)), (1.40, dict(door=110)), (1.62, dict(at=(0, 0, .1), body=(-2, 0, 0), head=(12, 0, 0), eye_c=(22, 0), eye_v=(22, 0), door=110)), (2.1, dict(jaw=13, head=(14, 0, 2))),
        (2.5, dict(vu=(.62, -.62, .10), vf=(.12, -.96, .10), vh=(0, 0), cu=(-.70, -.55, -.25), cf=(-.22, -.95, -.10), ch=(-20, 0), bottle=0, eye_v=(16, 0), clip=14)), (2.75, dict(lid=.75, eye_c=(14, 0), jaw=8, head=(8, 0, 0))),
        (3.05, dict(clip=2, door=98)), (3.3, dict(clip=14, door=0, at=(0, .1, 0), body=(3, 0, 0), lid=.45)), (3.42, dict(body=(-2, 0, 0), jaw=3)), (3.9, dict(lid=.08, head=(9, -8, -5), body=(0, 0, 0), at=(0, 0, 0), cu=STILL['cu'], cf=STILL['cf'], ch=STILL['ch'], eye_c=STILL['eye_c'])), (ATTACK, dict(STILL))])
    s = 1. if .58 < t < 1.12 else 0.; q = sin(t * 95) * s; p = add(p, at=(.10 * q, 0, .05 * sin(t * 71) * s), body=(0, 1.0 * q, 1.2 * sin(t * 83) * s), head=(0, 2.6 * sin(t * 88 + 1) * s, 2 * q), jaw=4 * abs(q), scarf=(26 * bump(t, .55, 1.3) + 10 * ring(t, 1.28, 9, 1.6), 20 * ring(t, .6, 11, 1.4)), door=7 * ring(t, 1.40, 17, 3.2) if 1.4 < t < 3.0 else 0., bottle=16 * ring(t, 1.3, 9, 1.8))
    for a in OUT: p = add(p, at=(0, 0, -.22 * bump(t, a, a + .3)), body=(-1.6 * bump(t, a, a + .32), 0, 0))
    p = add(p, body=(1.5 * ring(t, 3.3, 20, 5), 0, 0), head=(3 * ring(t, 3.32, 18, 4), 0, 0)); k = [i for i, a in enumerate((.55, .70, .88)) if a <= t < a + .10]; p['strike'] = 1. if k else 0.; p['turn'] = k[0] * 2.1 if k else 0.; p['shock'] = 1. if .58 < t < 1.14 and int(t * 30) % 3 else 0.
    p['fog'] = soft((t - 1.26) / .3) * (1 - soft((t - 2.7) / .6)); p['arcs'] = .8 + .5 * bump(t, .3, 1.3); return p


def bumped(t):
    """somebody drove into his foot"""
    p = keys(t, [(.10, dict(at=(-.55, 0, -.2), body=(0, -5, 0), head=(4, 10, -5), lid=.9, eye_c=(20, -20), eye_v=(26, -24), brow_v=(.3, 8), jaw=8, door=0)), (.30, dict(at=(.45, 0, .1), body=(0, 5, 0), head=(9, -8, -5), door=24, jaw=11)), (.52, dict(at=(-.2, 0, 0), body=(0, -2, 0), head=(11, 2, -12), door=4)), (.62, dict(door=0)), (1.1, dict(at=(0, 0, 0), body=(0, 0, 0), jaw=2, brow_v=(-.12, -10))), (1.6, dict(lid=0)), (2.0, dict(STILL))]); return add(p, scarf=(18 * ring(t, .05, 9, 1.5), 0), bottle=22 * ring(t, .05, 8, 1.6))


def zapped(t):
    """Livewire's own attack: the clip snaps at the road"""
    return keys(t, [(.20, dict(vu=(.86, .15, .48), vf=(.35, .30, .88), clip=30, eye_v=(6, 0), brow_v=(-.10, -8), jaw=2)), (.32, dict(vu=(.62, -.66, .30), vf=(.10, -.98, -.10), clip=2, jaw=12, body=(2, 0, -5), brow_v=(.25, 6), arcs=1.35)), (.44, dict(clip=20, vf=(.10, -.95, .20))), (.90, dict(STILL))])


def chilled(t):
    """Brain Freeze's own attack: he blows, without waking up"""
    return keys(t, [(.30, dict(head=(-8, -3, -8), jaw=5, body=(-3, 0, 0), brow_v=(.2, 0))), (.45, dict(head=(13, -3, -4), jaw=0, body=(3, 0, 0))), (.95, dict(head=(12, -2, 2))), (1.3, dict(STILL))])


def out_cold(t):
    """the plug really is out. He sags on his springs and hangs his head"""
    p = keys(t, [(.18, dict(at=(0, .2, .3), body=(-6, 0, 0), head=(-10, 0, 0), lid=.9, brow_v=(.4, 6), jaw=12)), (.75, dict(at=(0, 0, -1.9), body=(7, 4, 0), head=(13, 14, -10), lid=-.02, eye_v=(-44, -12), eye_c=(30, 0), brow_v=(-.05, -6), jaw=6, clip=26, vu=(.62, -.10, -.78), vf=(.20, -.18, -.96), cu=(-.60, 0, -.80), cf=(-.25, -.35, -.90), ch=(0, 0), arcs=0)), (1.0, dict(at=(0, 0, -1.5), jaw=5)), (1.25, dict(at=(0, 0, -1.65))), (1.6, dict(at=(0, 0, -1.6)))]); return add(p, door=16 * soft((t - .7) / .2) + 5 * ring(t, .9, 9, 2.4), scarf=(-14 * soft(t / .9), 0), bottle=14 * ring(t, .5, 8, 2))


def back_up(t): return {**out_cold(1.6 * (1 - soft(t / 1.1))), 'arcs': soft((t - .8) / .3)} if t < 1.1 else keys(t, [(1.1, {}), (1.5, {})])


CLIPS = {
    'Idle': (6., True, idle, 'Half of him nods off and jerks awake. The other half looks around and crackles'),
    'Attack': (ATTACK, False, attack, 'Lightning, the door flies open, three snowmen jump out. The door shuts and half of him is asleep again'),
    'Bump': (2., False, bumped, 'Somebody drove into his foot. He looks down, the door swings open a little and shuts'),
    'Zap': (.9, False, zapped, "Livewire's own attack. The clip snaps at the road at 0.32 s"),
    'Chill': (1.3, False, chilled, "Brain Freeze's own attack. Cold air from the beak from 0.45 to 0.95 s"),
    'KnockedOut': (1.6, False, out_cold, 'His legs give way like springs, his head hangs. Stays in the last pose'),
    'Revive': (1.5, False, back_up, 'Up again, starts where KnockedOut ends'),
}
EVENTS = {'Attack': dict(lightning=.55, door_open=1.28, **{'jump_%d' % (i + 1): a for i, a in enumerate(OUT)}, **{'land_%d' % (i + 1): round(a + FALL, 2) for i, a in enumerate(OUT)}, door_shut=3.3), 'Bump': dict(hit=0., snowman=.30), 'Zap': dict(fire=.32), 'Chill': dict(blow=.45, stop=.95), 'KnockedOut': dict(down=.75)}
FLASHES = ('FF_FX_Strike', 'FF_FX_Shock', 'FF_FX_Fog') + tuple('FF_Snowman_%d' % (i + 1) for i in range(RIDERS))              # only seen during Attack


# ---------------------------------------------------------------- numbers to matrices
def E(x, y, z): return Matrix.Rotation(radians(z), 4, 'Z') @ Matrix.Rotation(radians(y), 4, 'Y') @ Matrix.Rotation(radians(x), 4, 'X')
def at(p, m=Matrix()): return Matrix.Translation(p) @ m


def limb(shoulder, up, fore):
    """an elbow is a hinge, so both halves share the direction it bends in"""
    a, b = V(up).normalized(), V(fore).normalized(); x = a.cross(b); x = X if x.length < .12 else x.normalized(); x = -x if x.dot(X) < 0 else x
    def turn(d): z = -d; q = (x - z * x.dot(z)).normalized(); return Matrix((q, z.cross(q), z)).transposed().to_4x4()
    A, B_ = turn(a), turn(b); return at(shoulder, A), at(V((0, 0, -T.UPPER)), A.inverted() @ B_)


HOME = [V((-1.85, -.95, 9.98)), V((1.5, -.95, 9.98)), V((0, 1.0, 9.98))]       # where they stand on the bottom of the fridge
SMALL = .84                                               # they duck under the shelf, and are full size again on the way down


def snowman(i, t, body):
    """where snowman i is during the attack: on the bottom of the fridge, moving along with it, then one big jump onto the road. He looks to the front"""
    u = max(0, min(1, (t - OUT[i]) / FALL)); a = body @ T.B(*HOME[i]); q = a.lerp(LAND[i], u); q.z = a.z + (LAND[i].z - a.z) * u + 14 * u * (1 - u); seen = 1.24 < t < OUT[i] + FALL + .02; k = SMALL + (1 - SMALL) * soft((u - .15) / .4); squeeze = 1 - .16 * bump(t, OUT[i] - .2, OUT[i] + .08)
    lean = body.to_quaternion().slerp(Quaternion(), soft(u * 5)).to_matrix().to_4x4(); m = at(q, lean @ E(-14 * sin(pi * u), (-1, 1, 0)[i] * 9 * sin(pi * u * u), 0)); return m @ Matrix.Diagonal((k / squeeze ** .5, k / squeeze ** .5, k * squeeze, 1)) @ Matrix.Scale(1 if seen else .001, 4)


def matrices(p, t=0., attack_=False):
    o = {}; body = at(Z * T.HIP + V(p['at']), E(*p['body'])); o['FF_Body_Pivot'] = body; tiny = lambda k: Matrix.Scale(max(.001, k), 4)
    for s in T.ANKLE:
        a = T.ANKLE[s]; d = body @ T.HIPS[s] - a; k = d.length / T.leg_length(s); z = d.normalized(); y = V((0, 1, 0)); x = y.cross(z).normalized(); y = z.cross(x); o['FF_%s_Leg' % s] = at(a, Matrix((x, y, z)).transposed().to_4x4()) @ Matrix.Diagonal((k ** -.35, k ** -.35, k, 1))
    o['FF_Head'] = at(T.NECK, E(*p['head'])); j = T.P['FF_Jaw'].location if 'FF_Jaw' in T.P else V((0, 1.6, 2.8)); o['FF_Jaw'] = at(j, E(p['jaw'], 0, 0)); o['FF_Door'] = at(T.HINGE, E(0, 0, max(0, p['door']))); o['FF_Scarf'] = at(T.B(-2.2, 2.75, 20.3), E(0, p['scarf'][0], p['scarf'][1]))
    for k, e, b in (('Cold', 'eye_c', None), ('Volt', 'eye_v', 'brow_v')):
        c, nr, r = T.EYES[k]; o['FF_Eye_' + k] = at(c, E(*p[e][:1], 0, p[e][1])); w = nr.cross(Z.cross(nr).normalized())
        if k == 'Volt': o['FF_Brow'] = at(c + w * r * 1.34 + nr * r * .42 + w * p[b][0], Matrix.Rotation(radians(p[b][1]), 4, nr))
    o['FF_Lid'] = at(T.EYES['Cold'][0], E(-4 - 74 * p['lid'], 0, 0))
    o['FF_Flipper_Upper'], o['FF_Flipper_Fore'] = limb(T.SHOULDER['Flipper'], p['cu'], p['cf']); o['FF_Coil_Upper'], o['FF_Coil_Fore'] = limb(T.SHOULDER['Coil'], p['vu'], p['vf'])
    o['FF_Mitten'] = at(-Z * T.FORE, E(p['ch'][0], 0, p['ch'][1])); turn = (body @ o['FF_Flipper_Upper'] @ o['FF_Flipper_Fore'] @ o['FF_Mitten']).to_3x3().normalized(); o['FF_Bottle'] = at(T.GRIP, (turn.inverted() @ E(p['bottle'], .4 * p['bottle'], 0).to_3x3()).to_4x4())         # it always hangs down
    for s, n in ((1, 'FF_Clip_Out'), (-1, 'FF_Clip_In')): o[n] = at(V((.30 * s, 0, -T.FORE)), Matrix.Rotation(radians(-s * p['clip']), 4, 'Y'))
    o['FF_Sleepers'] = tiny(1 if p['door'] > .5 else 0)
    o['FF_FX_Hair'] = tiny(1 if p['arcs'] > .35 else 0); o['FF_FX_Clip'] = at(-Z * T.FORE) @ Matrix.Rotation(p['arcs'] * 5, 4, 'Z') @ tiny(p['arcs'] if p['arcs'] > .35 else 0)
    if attack_:
        tip = body @ o['FF_Coil_Upper'] @ o['FF_Coil_Fore'] @ V((0, 0, -T.FORE - 2.9)); o['FF_FX_Strike'] = at(tip, E(0, 0, 0)) @ Matrix.Rotation(p.get('turn', 0), 4, 'Z') @ tiny(p['strike']); o['FF_FX_Shock'] = Matrix.Rotation(int(t * 30) % 4 * pi / 2 if p['shock'] else 0, 4, 'Z') @ tiny(p['shock']); o['FF_FX_Fog'] = at(T.B(0, -2.8, 9.9 - .9 * p['fog'])) @ tiny(p['fog'])
        for i in range(RIDERS): o['FF_Snowman_%d' % (i + 1)] = snowman(i, t, body)
    return o


def pose(clip, t): return matrices(CLIPS[clip][2](t), t, clip == 'Attack')


def export(fps=30):
    """for the game: place, turn (x y z w) and size of every moving part inside its parent, in Blender's axes. One value means it never changes"""
    d = dict(axes='Blender: Z up, front -Y, metres. rot is x y z w', clips={})
    for c, (seconds, loop, _, about) in CLIPS.items():
        n = round(seconds * fps); fr = [pose(c, 0 if loop and i == n else i / fps) for i in range(n + 1)]; parts = {}
        for k in fr[0]:
            L = [f[k].decompose() for f in fr]; qs = []
            for _, q, _ in L: qs.append(-q if qs and q.dot(qs[-1]) < 0 else q)
            e = dict(loc=[[round(v, 3) for v in l] for l, _, _ in L], rot=[[round(v, 4) for v in (q.x, q.y, q.z, q.w)] for q in qs], size=[[round(v, 3) for v in s] for _, _, s in L])
            for x in e: e[x] = e[x][:1] if all(v == e[x][0] for v in e[x]) else e[x]
            if e['size'] == [[1, 1, 1]]: del e['size']
            parts[k] = e
        d['clips'][c] = dict(seconds=seconds, fps=fps, loop=loop, about=about, events=EVENTS.get(c, {}), parts=parts)
    return d
