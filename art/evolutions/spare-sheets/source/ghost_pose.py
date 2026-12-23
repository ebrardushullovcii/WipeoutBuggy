"""How a surfer moves under his sheet. Four clips on the shared surfer skeleton; the sheet copies the bones of the same frame, so both always fit.

Loaded by drape.py, spare_sheets.py and surfers.py.
"""
import types

SURF = {'__file__': os.path.join(LAST, 'surfers.py'), '__name__': 'surf'}
_argv, sys.argv = sys.argv, ['x']
exec(open(SURF['__file__'], encoding='utf8').read(), SURF)
sys.argv = _argv
set_pose, keyed, lowest = SURF['pose'], SURF['keyed'], SURF['lowest']
LOOKS = ('kip', 'coco', 'finn', 'luna', 'bo', 'june')

# arms up at the sides, like everybody who has ever been a ghost
ARMS = dict(ua=((-.90, -.16, .22), (.90, -.16, .22)), fa=((-.50, -.34, .78), (.50, -.34, .78)), hand=((0, 100, 0), (0, -100, 0)))
STILL = dict(body=(0, 0, 0), at=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), th=((-.14, -.02, -.98), (.14, -.02, -.98)), ca=((-.08, .06, -.98), (.08, .06, -.98)), foot=((0, 0, -6), (0, 0, 6)), **ARMS)


def add(p, **k):
    """Adds small amounts to some of the numbers of a pose."""
    def plus(a, b_): return tuple(plus(x, y) for x, y in zip(a, b_)) if isinstance(a, tuple) else a + b_
    return {**p, **{n: plus(p[n], v) for n, v in k.items()}}


def legs(a, wide=1.):
    """Short, very quick steps, because the sheet does not allow any others. a: where in the loop."""
    def one(s, q):
        front = sin(q)                                  # +1: this foot is in front
        lift = max(0, cos(q))                           # on its way forward
        return (s * .12, -.68 * front * wide - .10 * lift, -.80), (s * .06, -.24 * front * wide + .95 * lift, -.72), (30 * lift - 8 * front, 0, s * 8)
    r, l = one(-1, a), one(1, a + pi)
    return dict(th=(r[0], l[0]), ca=(r[1], l[1]), foot=(r[2], l[2]))


def run(f):
    """He can't see a thing and runs for his life. The others run from him."""
    a = tau * (f - 1) / 12
    p = dict(STILL, **legs(a))
    j = sin(2 * a)
    return add(p, body=(9 + 2 * j, 5 * sin(a), 5 * cos(a)), at=(.03 * sin(a), 0, 0), chest=(2, -5 * sin(a), 0), head=(-7 + 3 * j, 7 * cos(a), 9 * sin(a)),
               ua=((0, .10 * sin(a), .10 * j), (0, -.10 * sin(a), -.10 * j)), fa=((.14 * sin(a), 0, 0), (.14 * sin(a), 0, 0)))


def boo(f):
    """Meets somebody, rears up, and is at least as frightened himself. Frame 6 is the BOO."""
    t = f - 1
    k = ease([(0, 0), (3, -.6), (5, 1), (10, .85), (18, 0)], t)
    u, d, w = max(0, k), max(0, -k), sin(t * 2.3) * smoothstep(5, 6, t) * (1 - smoothstep(12, 18, t))
    p = dict(STILL, **legs(0, 1 - max(u, d)) if 0 < t < 18 else legs(0))
    spread = dict(th=((-.30, -.04, -.95), (.30, -.04, -.95)), ca=((-.22, .06, -.96), (.22, .06, -.96)), foot=((0, 0, -16), (0, 0, 16)))
    m = min(1, u + d)
    p = {**p, **{n: tuple(tuple(x + (y - x) * m for x, y in zip(a, b_)) for a, b_ in zip(p[n], spread[n])) for n in spread}}
    e = run(1)                                          # starts and ends in the first frame of the run
    for n in ('body', 'at', 'chest', 'head', 'ua', 'fa'): p[n] = tuple(x + (y - x) * m for x, y in zip(e[n], STILL[n])) if not isinstance(e[n][0], tuple) else tuple(tuple(x + (y - x) * m for x, y in zip(a, b_)) for a, b_ in zip(e[n], STILL[n]))
    return add(p, body=(-12 * u + 10 * d, 4 * w, 0), head=(-10 * u + 8 * d, 0, 9 * w), ua=((0, .06 * u, .42 * u - .25 * d), (0, .06 * u, .42 * u - .25 * d)), fa=((-.10 * u, .10 * u, .1 * u), (.10 * u, .10 * u, .1 * u)), at=(0, 0, -.10 * d))


SHOCK = dict(STILL, body=(-8, 0, 0), chest=(-8, 0, 0), head=(-14, 0, 0), ua=((-.72, -.10, .76), (.72, -.10, .76)), fa=((-.40, -.10, .95), (.40, -.10, .95)), th=((-.62, -.10, -.72), (.62, -.10, -.72)), ca=((-.55, .10, -.80), (.55, .10, -.80)), foot=((30, 0, -26), (30, 0, 26)))


def catch(f):
    """Jumps with fright, and while he is up there a sheet comes down. Looks left, looks right, decides to run."""
    t = f - 1
    p = keyed(t, (0, dict(STILL, at=(0, 0, -.10), body=(8, 0, 0))), (3, SHOCK), (7, SHOCK), (11, dict(STILL, at=(0, 0, -.14), body=(10, 0, 0))), (14, STILL), (17, dict(STILL, head=(0, 0, -34))), (21, dict(STILL, head=(0, 0, 34))), (24, run(1)))
    return p


def flight(t): return .42 * max(0, sin(pi * (t - 1) / 9)) if 1 < t < 10 else 0


HEIGHT = {'Spare_Catch': lambda f: flight(f - 1), 'Spare_Run': lambda f: .035 * abs(sin(tau * (f - 1) / 12)), 'Spare_Boo': lambda f: .10 * max(0, sin(pi * (f - 4) / 5)) if 4 < f < 9 else 0}
CLIPS = {'Spare_Catch': (25, catch), 'Spare_Boo': (19, boo), 'Spare_Run': (13, run)}


def put_pose(arm, clip_, f):
    """Poses the surfer for one frame of a clip, with his lowest point at the right height above the ground."""
    set_pose(arm, **CLIPS[clip_][1](f))
    ground(arm, HEIGHT[clip_](f))


def ground(arm, z):
    p = arm.pose.bones['pelvis']
    p.location += p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, z - lowest(arm)))
    bpy.context.view_layer.update()


def surfer(looks=('kip',), lod=0):
    """The crowd's skeleton with some of its looks, without surfboards."""
    names = ['surfer-%s_LOD%d' % (l, lod) for l in looks]
    with bpy.data.libraries.load(os.path.join(ART, 'surfers', 'crowd', 'surfer-crowd.blend')) as (a, b): b.objects = names + ['surfer-crowd']
    arm = next(o for o in b.objects if o.type == 'ARMATURE')
    for o in b.objects:
        bpy.context.scene.collection.objects.link(o)
        o.hide_viewport = o.hide_render = False
        if o.type != 'MESH': continue
        i = o.vertex_groups['board'].index
        bm = bmesh.new()
        bm.from_mesh(o.data)
        layer = bm.verts.layers.deform.active
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v[layer].get(i, 0) > .5], context='VERTS')
        bm.to_mesh(o.data)
        bm.free()
    arm.animation_data_clear()
    return arm, [o for o in b.objects if o.type == 'MESH']


def frozen(o):
    m = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    m.transform(o.matrix_world)
    return m
