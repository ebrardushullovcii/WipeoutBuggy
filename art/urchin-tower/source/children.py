"""The loose pieces: small urchins, Big Sister for the road, the beanbag and the seat belts.

python children.py                                    -> urchins.blend and the GLBs (not in Git)
python children.py look Urchin_Small:Urchin_Waddle:1 Urchin_Beanbag_Popped::1:LOD1 ...   -> work/children.png
"""
import os
import sys

ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/build.py', encoding='utf8').read())
from kit import _load                                                      # noqa: E402
import kit                                                                 # noqa: E402
L = _load('lighter', HERE + '/lighter.py')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
P.clear()
s = bpy.context.scene
s.render.fps = 30
SMALL = {}                                                                 # name: rig, meshes by level, clips


def rig_of(name, bones):
    data = bpy.data.armatures.new(name)
    rig = bpy.data.objects.new(name, data)
    s.collection.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode='EDIT')
    for n, at, parent in bones:
        b = data.edit_bones.new(n)
        b.head, b.tail = V(at), V(at) + Y * .15 * (1 if name == 'Urchin' else 4)          # along the axes of the model
        if parent: b.parent = data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    data.display_type = 'STICK'
    for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'
    return rig


def baby(cap, level, say):
    """A small urchin, piece by piece, so every piece can follow its bone. Built three times: 700, 250 and 90 triangles."""
    c, r = V((0, 0, .33)), .265
    say('body')
    ball(c - Z * .07 * (level == 2), (r, r, r * (.96 if level < 2 else 1.2)), ink, *((9, 6), (7, 4), (5, 3))[level])
    sides, many, low, wide = ((4, 44, -.62, 50), (3, 24, -.45, 54), (3, 13, -.3, 66))[level]
    for d in fan(many, V((0, -1, .12)).normalized(), wide, low):
        if d.angle(V((0, .1, 1))) < radians((36, 34, 34)[level]): continue        # room for the cap
        u, v, w = frame(d)
        l = .22 + .05 * max(0, d.z)
        b = len(G.vs)
        for h, k in ((-.03, .058), (l * .60, .036)): G.vs.extend([c + w * (r * .92 + h) + k * (1.25 if level == 2 else 1) * (u * cos(tau * j / sides) + v * sin(tau * j / sides)) for j in range(sides)])
        G.vs.append(c + w * (r * .92 + l))
        for j in range(sides):
            q = (j + 1) % sides
            face([b + j, b + q, b + sides + q, b + sides + j], ink, [(.3, .3), (.6, .3), (.6, .7), (.3, .7)])
            face([b + sides + j, b + sides + q, b + 2 * sides], tip, [(.3, .4), (.6, .4), (.45, .6)])
    n = (14, 8, 4)[level]
    for t, bone in (('peepface', 'awake'), ('napface', 'nap'), ('crossface', 'cross')):
        say('face_' + bone)
        b = len(G.vs)
        edge = [(cos(tau * (j + .5) / n), sin(tau * (j + .5) / n)) for j in range(n)]
        edge = [(x * abs(x) ** -.25, z * abs(z) ** -.25) for x, z in edge]      # rounder than square, squarer than round
        out = lambda x, z: c + V((x, -sqrt(max(.01, r * r - x * x - z * z)) - (.026, .036, .07)[level], z + .012))
        if level < 2: G.vs.append(out(0, 0))
        G.vs.extend([out(x * .188, z * .158) for x, z in edge])
        uv = [(.5 + x * .5, .5 + z * .5) for x, z in edge]
        if level == 2: face([b, b + 1, b + 2, b + 3], T[t], uv)
        else:
            for j in range(n): face([b, b + 1 + j, b + 1 + (j + 1) % n], T[t], [(.5, .5), uv[j], uv[(j + 1) % n]])
    if level < 2:
        for f, q in (('foot.L', 1), ('foot.R', -1)):
            say(f)
            ball((q * .13, -.06, .045), (.075, .11, .05), orange, *((6, 4), (5, 2))[level])
    say('cap')
    if cap == 'night':
        top = c + V((0, .02, r * .66))
        if level == 0:
            pts = [top + V(q) for q in ((0, 0, 0), (.01, .01, .10), (.07, .03, .20), (.18, .04, .23), (.27, .04, .16), (.31, .04, .06))]
            pipe(pts, [.185, .152, .108, .075, .046, .02], orange, 8, colors=lambda i, j: [cream, orange, cream, orange, cream][j])
            ball(pts[-1] + V((.01, 0, -.03)), .055, cream, 6, 4)
        elif level == 1:
            pipe([top, top + V((.01, .01, .09)), top + V((.10, .04, .21)), top + V((.30, .04, .08))], [.185, .15, .09, .03], orange, 5, colors=lambda i, j: [cream, orange, cream][j])
        else:
            b = len(G.vs)
            G.vs.extend([top + V((cos(tau * j / 5) * .21, sin(tau * j / 5) * .21, -.02)) for j in range(5)] + [top + V((.20, .04, .24))])
            for j in range(5): face([b + j, b + (j + 1) % 5, b + 5], cream if j == 3 else orange, [(.3, .4), (.6, .4), (.45, .6)])
    else:
        top = c + V((0, 0, r * .52))
        shell(top, (.215, .215, .215), yellow, 8, 89, *((10, 4), (7, 2), (5, 1))[level], thick=.01 if level == 0 else 0)
        xs, ks = ((-1, -.6, 0, .6, 1), (0, 1)) if level < 1 else ((-1, 1), (0, 1))
        if level < 2: sheet([[top + V((x * .20, -.13 - .16 * sqrt(max(0, 1 - x * x * (level == 0))) * k, .035 - .03 * k)) for x in xs] for k in ks], yellow, thick=.012 if level == 0 else 0)
        if level == 0: ball(top + V((0, 0, .215)), .035, orange, 6, 4)
    say('dummy')
    q = c + V((0, -r - .03, -.075))
    if level == 0:
        rod(q + Y * .02, q - Y * .025, .062, orange, 8)
        ring(q - Y * .05, X + Z * .4, .036, .011, cream, 7, 3)
    elif level == 1: rod(q + Y * .02, q - Y * .025, .062, orange, 5)


BONES = [('root', (0, 0, 0), None), ('roll', (0, 0, .33), 'root'), ('body', (0, 0, .33), 'roll'), ('face_awake', (0, -.25, .34), 'body'), ('face_nap', (0, -.25, .34), 'body'), ('face_cross', (0, -.25, .34), 'body'),
         ('cap', (0, .02, .50), 'body'), ('dummy', (0, -.29, .255), 'body'), ('foot.L', (.13, 0, .09), 'roll'), ('foot.R', (-.13, 0, .09), 'roll')]


def small():
    rig = rig_of('Urchin', BONES)
    at = {n: V(p) for n, p, _ in BONES}
    for name, cap in (('Urchin_Small', 'night'), ('Urchin_Yellow', 'school')):
        for level in (0, 1, 2):
            pieces, now = [], [None]

            def say(bone):
                if now[0] and G.vs: pieces.append((done('%s|%d' % (name + str(level), len(pieces)), O, None), now[0]))
                now[0] = bone
            start()
            baby(cap, level, say)
            say(None)
            o = L.join(pieces, name + ('_LOD%d' % level if level else ''), rig)
            SMALL.setdefault(name, []).append(o)
    return rig


def q_(x=0, y=0, z=0): return moves.rot(x, y, z)


def ease(a, b, t):
    t = max(0, min(1, (t - a) / (b - a)))
    return t * t * (3 - 2 * t)


def put(rig, **k):
    """bone=(shift, turn, size). Bones lie along the axes of the model, so a shift is just metres."""
    for p in rig.pose.bones: p.location, p.rotation_quaternion, p.scale = (0, 0, 0), (1, 0, 0, 0), (1, 1, 1)
    for n, (l, q, c) in k.items():
        p = rig.pose.bones[n.replace('foot_', 'foot.')]
        if l is not None: p.location = l
        if q is not None: p.rotation_quaternion = q
        if c is not None: p.scale = (c, c, c) if not isinstance(c, tuple) else c


OFF, ON = (None, None, .001), (None, None, 1.)
def faces(which): return {'face_' + n: ON if n == which else OFF for n in ('awake', 'nap', 'cross')}


BACK = -62                                                                 # how far it lies back when it sleeps


def waddle(rig, f):
    a = tau * (f - 1) / 24
    c, k = sin(a), abs(cos(a))
    put(rig, body=((.02 * c, 0, .045 * k), q_(4, 13 * c, 7 * c), (1 + .03 * (1 - k), 1 + .03 * (1 - k), 1 - .05 * (1 - k))), cap=(None, q_(0, -9 * sin(a - .7), 0), None),
        foot_L=((0, -.10 * cos(a), .09 * max(0, c)), q_(-22 * max(0, c)), None), foot_R=((0, .10 * cos(a), .09 * max(0, -c)), q_(-22 * max(0, -c)), None), **faces('awake'))


def lying(rig, t, breath=0., face_='nap', extra=0.):
    w = 1 + .035 * breath
    put(rig, body=((0, .05 * t, -.03 * t + .012 * breath), q_(BACK * t, 0, 6 * t), (w, w, w)), cap=(None, q_(10 * t, 14 * t + 3 * breath, 0), None), dummy=(None, None, 1 + .10 * max(0, breath)),
        foot_L=((.04 * t, -.13 * t, .06 * t), q_(-70 * t, 0, 14 * t), None), foot_R=((-.04 * t, -.13 * t, .06 * t), q_(-70 * t, 0, -14 * t), None), **faces(face_))


def lie_down(rig, f):
    t = (f - 1) / 24
    k = ease(.30, .75, t)
    lying(rig, k + .10 * sin(pi * ease(.7, 1, t)), 0, 'awake' if t < .5 else 'nap')
    if t < .3:                                                             # one last yawn stretch
        h = sin(pi * t / .3)
        p = rig.pose.bones['body']
        p.scale = (1 - .06 * h, 1 - .06 * h, 1 + .14 * h)


def sleep(rig, f): lying(rig, 1, sin(tau * (f - 1) / 60))


def stepped(rig, f):
    """Squashed at frame 3, cross until frame 14, then it rolls off to its own left and is gone at the end."""
    t = f - 1
    if t <= 4:
        k = sin(pi * min(1, t / 4))
        lying(rig, 1, 0, 'nap')
        p = rig.pose.bones['roll']
        p.scale, p.location = (1 + .35 * k, 1 + .35 * k, 1 - .62 * k), (0, 0, -.20 * k)
        return
    up = ease(4, 9, t)
    lying(rig, 1 - up, 0, 'cross')
    hop = .32 * sin(pi * ease(4, 11, t))
    go = max(0, t - 14) / 16
    x = 2.6 * go * go * (1.6 - .6 * go)
    p = rig.pose.bones['roll']
    k = max(.001, 1 - ease(26, 30, t))
    p.location, p.rotation_quaternion, p.scale = (x, 0, hop + .08 * abs(sin(go * 9)) - .33 * (1 - k)), q_(0, degrees(x / .33) * .8, 0), (k, k, k)
    b = rig.pose.bones['body']
    if t < 14: b.rotation_quaternion = b.rotation_quaternion @ q_(0, 0, 12 * sin((t - 8) * 1.6) * (t > 8))
    d = rig.pose.bones['dummy']                                            # out goes the pacifier
    fly = ease(3, 12, t)
    d.location, d.scale = (.05, -.9 * fly, .5 * sin(pi * fly) - .25 * fly), ((max(.001, 1 - ease(8, 13, t)),) * 3)


def pop(rig, f):
    t = (f - 1) / 12
    lying(rig, 1, 0, 'awake')
    k = 1 + .45 * ease(0, .45, t) if t < .5 else max(.001, 1.45 * (1 - ease(.5, .75, t)))
    rig.pose.bones['roll'].scale = (k, k, k)


def seat(rig, f):
    """On the bumper: sits, looks about and swings its feet. Loop."""
    a = tau * (f - 1) / 48
    put(rig, body=((0, 0, .02 * abs(sin(a * 2))), q_(-8 + 3 * sin(2 * a), 5 * sin(a), 16 * sin(a)), None), cap=((0, 0, 0), q_(0, 9 * sin(a * 2 + .8), 0), None),
        foot_L=((0, -.16, .05), q_(-60 + 18 * sin(a * 4)), None), foot_R=((0, -.16, .05), q_(-60 - 18 * sin(a * 4)), None), **faces('awake'))


CLIPS = {'Urchin_Waddle': (25, waddle), 'Urchin_LieDown': (25, lie_down), 'Urchin_Sleep': (61, sleep), 'Urchin_Stepped': (31, stepped), 'Urchin_Pop': (13, pop), 'Urchin_Ride': (49, seat)}

# ---- Big Sister
S_BONES = [('root', (0, 0, 0), None), ('body', (0, 0, 1.45), 'root'), ('lids', (0, -1.0, 1.65), 'body'), ('phone', (.1, -.8, 1.1), 'body'), ('foot.L', (.45, -.2, .2), 'root'), ('foot.R', (-.45, -.2, .2), 'root')]


def big():
    rig = rig_of('UrchinSister', S_BONES)
    at, out = V((0, 0, 1.45)), []
    for level in (0, 1, 2):
        start(); sister(at, .96, level + 1); sister_face(at, .96, level); a = done('s1', O)
        start(); sister_lids(at, .96, level); b = done('s2', O)
        start(); phone_arms(at, .96, level=level); c = done('s3', O)
        if level: a = L.lighter(a, 1, 0, 24, level)                        # the simple spines
        parts = [(a, 'body'), (b, 'lids'), (c, 'phone')]
        for k, n in ((1, 'foot.L'), (-1, 'foot.R')):
            start()
            q = ((10, 6), (7, 4), (5, 2))[level]
            ball((k * .48, -.30, .24), (.27, .46, .22), cream, *q)
            if level < 2: ball((k * .48, -.30, .12), (.30, .50, .12), teal, q[0], q[1] - 2)
            parts.append((done('s' + n, O), n))
        out.append(L.join(parts, 'Urchin_Sister' + ('_LOD%d' % level if level else ''), rig))
        if level: bpy.data.objects.remove(P['s1'])
    return rig, out


def sister_idle(rig, f):
    a = tau * (f - 1) / 60                                                 # nods twice to every bar, a slow blink in between
    n = max(0, sin(2 * a)) ** 2
    blink = max(0, 1 - abs(f - 44) / 5)
    put(rig, body=((0, 0, -.05 * n), q_(5 * n, 3 * sin(a), 0), None), lids=(None, q_(26 * blink), None), phone=((0, 0, .03 * sin(4 * a)), q_(3 * sin(2 * a), 0, 2 * sin(a)), None),
        foot_R=(None, q_(-16 * max(0, sin(2 * a - .4))), None))


def sister_stepped(rig, f):
    """Someone stepped on her. One look, one sigh, back to the phone."""
    t = f - 1
    k = sin(pi * min(1, t / 5))
    look = ease(5, 9, t) * (1 - ease(19, 25, t))
    sigh = sin(pi * ease(15, 26, t))
    put(rig, body=((0, 0, -.38 * k - .06 * sigh), q_(-9 * look, 7 * look, 0), (1 + .10 * k + .02 * sigh, 1 + .10 * k + .02 * sigh, 1 - .22 * k)), lids=(None, q_(-15 * look + 22 * sigh), None), phone=((0, 0, -.35 * look), q_(24 * look), None))


def sister_leave(rig, f):
    """Used up. She rolls her eyes shut, turns round and sinks into the sand, still looking at her phone."""
    t = (f - 1) / 45
    turn, down = ease(.12, .55, t), ease(.55, 1, t)
    a = turn * 18
    put(rig, body=((0, 0, .10 * abs(sin(a)) * (turn < 1)), q_(6, 6 * sin(a) * (turn < 1), 0), None), lids=(None, q_(30 * sin(pi * ease(0, .2, t))), None), foot_L=((0, 0, .15 * max(0, sin(a)) * (turn < 1)), None, None), foot_R=((0, 0, .15 * max(0, -sin(a)) * (turn < 1)), None, None),
        root=((0, 0, -3.6 * down), q_(0, 0, 150 * turn), None))


S_CLIPS = {'Sister_Idle': (61, sister_idle), 'Sister_Stepped': (31, sister_stepped), 'Sister_Leave': (46, sister_leave)}


# ---- the beanbag
def bag():
    c, r = V((0, 0, 1.62)), 4.0
    start()
    beanbag_shape(c, r, 36, 18)
    ring(c + V((0, 0, .93)) * r + V((0, -.1, .5)), X, .42, .13, orange, 14, 6)           # a loop to carry it by
    closed = done('Urchin_Beanbag', O)
    start()
    beanbag_shape(c - Z * .25, r * .92, 24, 12, 1.5)
    from mathutils.bvhtree import BVHTree
    t = BVHTree.FromPolygons(G.vs, G.fs)
    m = c + Z * .1
    for k, d in enumerate(fan(62, None, 0, -.12)):
        hit, n, _, _ = t.ray_cast(m + d * 9, -d)
        if not hit: continue
        d2 = (d + Z * .12).normalized()
        l = (2.1 if k % 3 else 2.8) * (1 if d.z > .1 else .8)
        spine(hit - d2 * .5, d2, l, .25, 'plain', 0, 6, 0)
        if k % 2 == 0:                                                     # the cloth around it is torn
            u, v, w = frame(n)
            for j in range(3):
                q = u * cos(tau * j / 3 + k) + v * sin(tau * j / 3 + k)
                p = q.cross(w)
                b = len(G.vs)
                G.vs.extend([hit + q * .22 + p * .22, hit + q * .22 - p * .22, hit + q * .60 + w * .42])
                G.vs.extend([V(q2) - w * .02 for q2 in G.vs[b:b + 3]])
                face([b, b + 1, b + 2], cream, None, False); face([b + 5, b + 4, b + 3], bean, None, False)
    for k in range(26):                                                    # the filling
        a = k * 2.39996
        q = 3.6 + 1.05 * ((k * 7) % 10) / 10
        ball(V((cos(a) * q, sin(a) * q, .10)), .10 + .05 * (k % 3), cream, 6, 4)
    popped = done('Urchin_Beanbag_Popped', O)
    out = {}
    for o in (closed, popped):
        n = o.name
        out[n] = [o] + [L.join([(L.lighter(o, k, b, 24, i), None)], '%s_LOD%d' % (n, i)) for i, k, b in ((1, .36, .25), (2, .12, .45))]
        L.join([(o, None)], n)
    return out


# ---- on the car: where three of them sit, in the space of the buggy, and a belt for each
RIDE = [((-.50, -1.90, .60), 12, .52), ((0., -1.97, .60), 0, .52), ((.50, -1.90, .60), -12, .52)]


def belt():
    """One lap belt with a buckle, for an urchin that sits at the origin. Same scale as the urchin."""
    start()
    c = V((0, 0, .27))
    pts = [c + V((cos(a) * .315, sin(a) * .335, -.05 * sin(a) - .02)) for a in [radians(-196 + 212 * i / 12) for i in range(13)]]
    sheet([[p + Z * h for p in pts] for h in (-.035, .035)], navy, thick=.014)
    q = c + V((0, -.345, .03))
    box(q, (.12, .035, .10), steel, .015)
    box(q - Y * .02, (.05, .02, .045), red, .008)
    return done('Urchin_SeatBelt', O)


child = small()
sis, sis_meshes = big()
bags = bag()
strap = belt()
MESH = {**{n: (child, m, CLIPS) for n, m in SMALL.items()}, 'Urchin_Sister': (sis, sis_meshes, S_CLIPS), **{n: (None, m, {}) for n, m in bags.items()}, 'Urchin_SeatBelt': (None, [strap], {})}
for n, (_, m, _) in MESH.items(): print('OUT', n, [L.count(o) for o in m], [[round(q, 2) for q in o.dimensions] for o in m[:1]], [x.name for x in m[0].data.materials])
os.makedirs(HOME + '/work', exist_ok=True)

if ARGS and ARGS[0] == 'look':
    from PIL import Image
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.60, .78, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    l = bpy.data.lights.new('L', 'SUN'); l.energy = 3.6; l.angle = .1; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); o.rotation_euler = (.77, 0, -.56)
    g = bpy.data.meshes.new('g'); g.from_pydata([(-200, -200, 0), (200, -200, 0), (200, 200, 0), (-200, 200, 0)], [], [(0, 1, 2, 3)]); s.collection.objects.link(bpy.data.objects.new('g', g))
    m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .47, .30, 1); g.materials.append(m)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = 10; s.cycles.use_denoising = True
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'
    s.render.resolution_x = s.render.resolution_y = int(os.getenv('PX', '360'))
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60
    im = []
    for j in ARGS[1:]:
        n, clip, f, *lod = j.split(':')
        rig, ms, clips = MESH[n]
        for _, q, _ in MESH.values():
            for o in q: o.hide_render = True
        o = ms[int(lod[0][-1]) if lod else 0]
        o.hide_render = False
        if clip: clips[clip][1](rig, int(f))
        elif rig: put(rig, **(faces('nap') if rig is child else {}))
        k = {'Urchin_Sister': 4.4, 'Urchin_SeatBelt': 1.2}.get(n, 12.5 if 'bag' in n else 1.35)
        az, el = radians(float(os.getenv('AZ', '-28'))), radians(float(os.getenv('EL', '16')))
        t = V((0, 0, k * .36)); cam.location = t + V((sin(az) * cos(el), -cos(az) * cos(el), sin(el))) * k * 1.75; cam.rotation_euler = (t - cam.location).to_track_quat('-Z', 'Y').to_euler()
        s.render.filepath = HOME + '/work/c_.png'; bpy.ops.render.render(write_still=True); im.append(Image.open(s.render.filepath).convert('RGB'))
    n = min(int(os.getenv('COLS', '6')), len(im)); W = im[0].size[0]
    sh = Image.new('RGB', (W * n, W * ((len(im) + n - 1) // n)))
    for k, i in enumerate(im): sh.paste(i, (k % n * W, k // n * W))
    sh.save(HOME + '/work/children.png')
    raise SystemExit
exec(compile(open(HERE + '/children_save.py', encoding='utf8').read(), 'children_save.py', 'exec'))
