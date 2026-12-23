"""What all six finds share: the truck's modelling kit, one set of colours, and small helpers for eyes, bulbs and parts that move."""
import os, sys
from math import degrees, hypot, atan2, exp
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); ART = os.path.dirname(ROOT)
for p in (HERE, os.path.join(ART, 'monster-truck', 'source')):
    if p not in sys.path: sys.path.append(p)
import kit
from kit import *
kit.ROOT = ROOT; kit.MAPS = MAPS = os.path.join(HERE, 'maps')
ROOT = os.path.dirname(HERE); ART = os.path.dirname(ROOT)

# name: colour, roughness, metal, more
COL = dict(
    gold=('#ffb21e', .24, .55, dict(wear=.25, grain=.3)), goldd=('#d98412', .3, .6, {}), beak=('#ff8a2a', .3, .55, dict(wear=.2)), velvet=('#b3122e', .85, 0, dict(wear=.1, grain=.7)), velvetd=('#7d0c22', .9, 0, {}),
    white=('#fff8ea', .35, 0, dict(wear=0)), ink=('#14182a', .35, 0, dict(wear=.1)), iris=('#19a3b8', .2, 0, dict(wear=0, grain=.2)), cream=('#fff0cf', .5, 0, {}), red=('#ef4236', .42, 0, {}), teal=('#12a7b5', .42, 0, {}), navy=('#17335a', .45, 0, {}),
    yellow=('#ffc21f', .42, 0, {}), orange=('#ff7a22', .42, 0, {}), green=('#3da34d', .5, 0, {}), pink=('#ff8fa0', .5, 0, {}), wood=('#b8733a', .7, 0, dict(grain=1)), woodd=('#7c4825', .75, 0, dict(grain=1)), straw=('#e8b64a', .8, 0, dict(grain=1)),
    sand=('#efc98d', .92, 0, dict(wear=.15, grain=.8, bump=.25, bump_scale=9)), sandd=('#d6a263', .95, 0, dict(wear=.1, grain=.8, bump=.25, bump_scale=9)), stone=('#a9a7a0', .8, 0, dict(grain=.9)), water=('#2fb4e0', .08, 0, dict(wear=0, grain=.6, ao=.1)), foam=('#f4feff', .4, 0, dict(wear=0)),
    chrome=('#c9d3da', .2, .9, dict(wear=.2)), steel=('#7e8b96', .35, .8, {}), rust=('#a4522a', .75, .2, dict(grain=1)), tyre=('#23252d', .75, 0, dict(wear=.3)), skin=('#f7b58c', .5, 0, dict(wear=.1)), nose=('#ee7f66', .45, 0, dict(wear=.1)), beard=('#f6f3ec', .75, 0, dict(wear=.1, grain=.4)), feather=('#fbfaf5', .7, 0, dict(wear=0, grain=.4)), grey=('#8d9cab', .7, 0, dict(wear=0)),
    moss=('#6f9d3c', .95, 0, dict(grain=1)), brick=('#b5533c', .85, 0, dict(grain=1)))
_m = {}
def M(k):
    if k not in _m or _m[k].name not in bpy.data.materials:
        if k.startswith('glow'): _m[k] = glow('F_' + k, dict(glowy='#ffd866', glowr='#ff5a4a', gloww='#fff4d6')[k], 3)
        else: c, r, m, q = COL[k]; q = dict(dict(wear=.45, grain=.5, ao=.6), **q); _m[k] = Paint('F_' + k, c, r, m, **q).finish()
    return _m[k]
def forget(): _m.clear(); Paint.images.clear()
def rx(d): return Matrix.Rotation(radians(d), 3, 'X')
def ry(d): return Matrix.Rotation(radians(d), 3, 'Y')
def rz(d): return Matrix.Rotation(radians(d), 3, 'Z')


class Find:
    """A find made of rigid parts. Every part has a turning point and a parent, and becomes one bone later.
    A move is a dictionary: part=(rx, ry, rz) in degrees, or part=dict(rot=, move=, size=). Sizes follow the part's own `axis` and never reach its children."""
    def __init__(s, name): s.name = name; s.parts = {}; s.extra = None; s.col = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(s.col)
    def add(s, name, ob, at=(0, 0, 0), parent=None, axis=None):
        obs = ob if isinstance(ob, (list, tuple)) else [ob]; obs = [o.build(name) if isinstance(o, kit.Mesh) else o for o in obs]; o = join(name, obs) if len(obs) > 1 else obs[0]
        for c in list(o.users_collection): c.objects.unlink(o)
        s.col.objects.link(o); o.name = o.data.name = s.name + '_' + name; s.note(name, o, at, parent, axis); return o
    def note(s, name, o, at, parent, axis):
        B = np.eye(3)
        if axis is not None: y = np.array(tuple(V(axis).normalized())); x = np.cross(y, (0, 0, 1)); x /= np.linalg.norm(x); B = np.stack([x, y, np.cross(x, y)], 1)
        s.parts[name] = dict(ob=o, at=np.array(tuple(V(at))), parent=parent, B=B)
    def shift(s, first, k, off):
        """Makes `first` and everything on it k times as big and moves it. Painted signs stay in place on it, because this happens after baking."""
        s.later = (first, k, np.array(off, float))
    def settle(s):
        if not getattr(s, 'later', None): return s
        first, k, off = s.later; s.later = None; on = {first}
        for n, p in s.parts.items():
            if n in on or p['parent'] in on: on.add(n); p['ob'].data.transform(Matrix.Translation(V(off)) @ Matrix.Diagonal((k, k, k, 1))); p['at'] = p['at'] * k + off
        return s
    def tris(s): return sum(tri_count(p['ob']) for p in s.parts.values())
    def solve(s, q=None):
        """{part: 4 x 4 matrix that carries it from where it was built to where it is now}"""
        q = q or {}; R, P, Z_, out = {}, {}, {}, {}
        for n, p in s.parts.items():
            v = q.get(n, {}); v = v if isinstance(v, dict) else dict(rot=v); a, b, c = [radians(x) for x in v.get('rot', (0, 0, 0))]; r = turn(a, b, c); z = v.get('size', 1); k = np.array(z if isinstance(z, tuple) else (z,) * 3, float); k[1] *= v.get('stretch', 1); u = p['parent']; off = np.array(v.get('move', (0, 0, 0)), float)
            if u: R[n] = R[u] @ r; P[n] = P[u] + R[u] @ (Z_[u] @ (p['at'] - s.parts[u]['at']) + off)
            else: R[n] = r; P[n] = p['at'] + off
            Z_[n] = p['B'] @ np.diag(k) @ p['B'].T
        if s.extra: s.extra(q, R, P, Z_)
        for n, p in s.parts.items(): M_ = np.eye(4); M_[:3, :3] = R[n] @ Z_[n]; M_[:3, 3] = P[n] - M_[:3, :3] @ p['at']; out[n] = M_
        return out
def turn(a, b, c):
    ca, sa, cb, sb, cc, sc = cos(a), sin(a), cos(b), sin(b), cos(c), sin(c); return np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]]) @ np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])


def eye(m, c, r, look=(0, -1, 0), iris='iris', big=.62):
    """Ball with iris, pupil and two highlights, looking along `look`."""
    c = V(c); d = V(look).normalized(); q = d.to_track_quat('-Y', 'Z').to_matrix(); m.ball(c, r, M('white'), 18, 10)
    for k, s_, mat, off in ((big, .22, iris, .90), (big * .58, .2, 'ink', .955)): m.ball(c + d * r * off * .985, (r * k, r * s_ * .55, r * k), M(mat), 16, 6, q)
    for x, z, k in ((-.2, .24, .16), (.2, -.2, .08)): m.ball(c + d * r * 1.03 + q @ V((x * r, 0, z * r)), (r * k, r * .05, r * k), M('white'), 8, 4, q)
def lid(m, c, r, mat, open_=.4, tilt=0, n=16):
    """Upper eyelid: a piece of a slightly bigger ball. open_ 0 is shut, 1 wide open."""
    c = V(c); R = ry(tilt); rows = []; a0 = radians(-62 + 122 * open_); L = 6
    for i in range(L + 1):
        t = a0 + (pi * .98 - a0) * i / L; rows.append([c + R @ V((r * 1.07 * sin(u) * 1, -r * 1.09 * cos(u) * cos(t), r * 1.07 * cos(u) * sin(t))) for u in np.linspace(-pi / 2, pi / 2, n)])
    m.sheet(rows, mat, r * .09)
def bulbs(m, pts, r=.05, mat='glowy'):
    for p in pts: m.ball(p, r, M(mat), 8, 5)
def surfer(names=('surfer-coco_LOD0',), at=(0, 0, 0), turn=0, folder='crowd', file='surfer-crowd.blend'):
    """Somebody one and a half metres tall, for size."""
    with bpy.data.libraries.load(os.path.join(ART, 'surfers', folder, file)) as (a, b): b.objects = [n for n in a.objects if n in names]; b.actions = ['Idle']
    out = []
    for o in b.objects:
        bpy.context.scene.collection.objects.link(o); arm = o.parent; arm.name in bpy.context.scene.collection.objects or bpy.context.scene.collection.objects.link(arm); arm.animation_data_create(); arm.animation_data.action = b.actions[0]; arm.animation_data.action_slot = b.actions[0].slots[0]; arm.location = at; arm.rotation_euler = (0, 0, radians(turn)); o.hide_render = False; o.hide_set(False); out.append(o)
    return out
def buggy(at=(0, 0, 0), turn=0):
    with bpy.data.libraries.load(os.path.join(ART, 'hero-buggy', 'buggy.blend')) as (a, b): b.collections = ['HERO BUGGY']
    e = bpy.data.objects.new('buggy', None); bpy.context.scene.collection.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = b.collections[0]; e.location = at; e.rotation_euler = (0, 0, radians(turn)); return e


# ---------------------------------------------------------------- writing on things
LABELS = {}
def label(img, base, at, right, up, w, h, depth=.3):
    """The colour `base` with a picture from maps/ projected onto it. Pictures come from maps.py."""
    if img not in LABELS or LABELS[img].name not in bpy.data.materials:
        c, r, m, q = COL[base]; q = dict(dict(wear=.3, grain=.4, ao=.5), **q); LABELS[img] = Paint('F_' + img, c, r, m, **q).decal(img, projector(img, at, right, up, w, h, depth), .35, strength=1).finish()
    return LABELS[img]


# ---------------------------------------------------------------- moves
FPS = 30
def K(t, *keys, soft=True):
    """Value at time t from (time, value) pairs. Values are numbers or tuples. Holds before the first and after the last."""
    if t <= keys[0][0]: return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t < b:
            u = (t - a) / (b - a); u = u * u * (3 - 2 * u) if soft else u
            return tuple(p + (q - p) * u for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u
    return keys[-1][1]
def S(t, period, phase=0): return sin(tau * (t / period + phase))
def shake(t, at, hz=9, fade=5): return 0 if t < at else exp(-(t - at) * fade) * sin((t - at) * tau * hz)
class Clip:
    def __init__(s, seconds, fn, loop=False, about=''): s.seconds, s.fn, s.loop, s.about = seconds, fn, loop, about; s.frames = round(seconds * FPS)
