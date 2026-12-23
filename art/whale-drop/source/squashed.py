"""Rig and clips for the squashed surfer. Writes squashed-surfer.blend and .glb. Stands facing -Y, feet at the origin."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from anim import Track, rot, ease, bump, use
import math
B = {'root': ((0, 0, 0), (0, 0, .3), None), 'hips': ((0, 0, .86), (0, 0, 1.12), 'root'), 'chest': ((0, 0, 1.12), (0, 0, 1.42), 'hips'), 'head': ((0, 0, 1.42), (0, 0, 1.8), 'chest'), 'hair': ((0, 0, 1.8), (0, 0, 2.1), 'head')}
for s, t in ((1, '_L'), (-1, '_R')): B['arm' + t] = ((s * .3, 0, 1.33), (s * .78, 0, 1.42), 'chest'); B['fore' + t] = ((s * .78, 0, 1.42), (s * 1.25, 0, 1.75), 'arm' + t); B['leg' + t] = ((s * .2, 0, .86), (s * .7, 0, .1), 'hips')
P = {n: V(b[0]) for n, b in B.items()}


def weights(o):
    c = coords(o); x, y, z = c.T; ax = np.abs(x); W = {}; arm = st(ax, .26, .5) * st(z, .98, 1.1) * (1 - st(ax, .0, .42) * 0) ; hd = (z > 1.36) & (ax < .46); arm = np.where(hd, 0, arm)
    f = st(ax, .62, .92); lg = 1 - st(z, .66, .9)
    for s, t in ((1, '_L'), (-1, '_R')): m = (x * s > 0); W['arm' + t] = arm * (1 - f) * m; W['fore' + t] = arm * f * m; W['leg' + t] = lg * m
    r = (1 - arm) * (1 - lg); a = st(z, .95, 1.2); b = st(z, 1.34, 1.5); h = st(z, 1.62, 1.9)
    W.update(hips=r * (1 - a), chest=r * a * (1 - b), head=r * b * (1 - h), hair=r * b * h); return put(o, four(W))


def build(leg, hips, chest, head, hair, arms=(0, 0), fore=(0, 0), M=None, legs=(0, 0), y=0, z=0):
    """Pitches are absolute, in degrees. 0 stands, -90 lies face up. The feet are the anchor."""
    M = M or Matrix(); M = M @ Matrix.Translation((0, y, z)); w = {'root': Matrix()}; R = {k: rot(v) for k, v in dict(leg=leg, hips=hips, chest=chest, head=head, hair=hair).items()}
    p = R['leg'] @ P['hips']; at = {}
    for n, k, prev in (('hips', 'hips', None), ('chest', 'chest', 'hips'), ('head', 'head', 'chest'), ('hair', 'hair', 'head')):
        if prev: p = at[prev] + R[prev] @ (P[n] - P[prev])
        at[n] = p; w[n] = M @ Matrix.Translation(p) @ R[k].to_4x4() @ Matrix.Translation(-P[n])
    for i, t in enumerate(('_L', '_R')):
        w['leg' + t] = M @ Matrix.Translation(at['hips'] + R['hips'] @ (P['leg' + t] - P['hips'])) @ rot(leg + legs[i]).to_4x4() @ Matrix.Translation(-P['leg' + t])
        w['arm' + t] = w['chest'] @ about(P['arm' + t], rot(arms[i])); w['fore' + t] = w['arm' + t] @ about(P['fore' + t], rot(fore[i]))
    return w


def flat(f, amp=1, n=30):
    t = tau * f / n; s = lambda k, p: amp * k * sin(t + p); return build(-90, -90 + s(1.5, 0), -90 + s(2, .8), -90 + abs(s(5, 1.6)), -90 + 5 * amp + s(6, 2.2), (s(5, 1) + 4 * amp, s(5, 2.6) + 4 * amp), (s(12, 0) + 9 * amp, s(12, 1.7) + 9 * amp), legs=(-abs(s(5, 3)), -abs(s(5, 4.4))), y=-1.0, z=.07)


def splat(f):
    k = 3.2 * math.exp(-f / 5) + (1 - math.exp(-f / 5)) if f else 0; return flat(f * 3 if f < 10 else 0 + f * 3, k if f < 20 else 1)


def peel(f):
    k = lambda a, b: Track(v=[(a, -90), (b, 24, 'in'), (b + 6, -15), (b + 11, 9), (b + 16, -4), (b + 20, 0)])('v', f)
    ar = Track(a=[(0, 4), (10, -40), (24, 35), (31, -30), (38, 18), (45, 0)]); lean = Track(y=[(12, -1), (28, 0)])('y', f)
    return build(k(14, 27), k(11, 26), k(6, 24), k(2, 21), k(0, 19), (ar('a', f), ar('a', f + 2)), (ar('a', f - 3), ar('a', f - 1)), y=lean, z=.07 * (1 - ease(f / 26)))


def walk(f):
    t = tau * f / 20; s = sin(t); c = cos(t); M = Matrix.Translation(Z * .1 * abs(c)) @ rot(0, 11 * c, 0).to_4x4() @ rot(0, 0, 28 * s).to_4x4()
    return build(4 * s, 7 + 4 * sin(2 * t), 15 + 9 * sin(2 * t - .7), 4 + 13 * sin(2 * t - 1.5), -12 + 20 * sin(2 * t - 2.2), (26 * s + 8, -26 * s + 8), (34 * sin(t - .8) + 10, -34 * sin(t - .8) + 10), M=M)


def flutter(f):
    t = tau * f / 36; M = Matrix.Translation(V((.7 * sin(t), .25 * sin(2 * t), .3 * cos(2 * t) + 1.0))) @ rot(8 * cos(t), 30 * cos(t), 12 * sin(t)).to_4x4()
    b = 16 * sin(2 * t); return build(-90 - b, -90 - b * .3, -90 + b * .4, -90 + b, -90 + b * 1.5, (b, b), (b * 1.5, b * 1.5), M=M, y=-1.0, z=0)


if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=WORK + '/flat.blend'); S = bpy.context.scene; S.render.fps = 30
    for o in list(D.objects):
        if o.name not in ('Flat', 'Flat_Low'): D.objects.remove(o)
    a, b = D.objects['Flat'], D.objects['Flat_Low']; a.name = a.data.name = 'Squashed_LOD0'; b.name = b.data.name = 'Squashed_LOD1'
    for o in (a, b): o.location = (0, 0, 0); weights(o)
    arm = rig('Squashed', B, [a, b])
    for n, l, lp, fn in (('Squashed_Splat', 20, False, splat), ('Squashed_Flat_Loop', 30, True, flat), ('Squashed_Peel', 47, False, peel), ('Squashed_Walk', 20, True, walk), ('Squashed_Flutter', 36, True, flutter)): world_clip(arm, B, n, l, lp, fn)
    S.frame_start, S.frame_end = 1, 21; arm['forward'] = '-Y'; D.orphans_purge(do_recursive=True); export(ROOT + '/squashed-surfer.glb', [arm, a]); export(ROOT + '/squashed-surfer_LOD1.glb', [arm, b], False)
    use(arm, 'Squashed_Walk', 1); b.hide_set(True); b.hide_render = True; bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/squashed-surfer.blend', compress=True); print('SQUASHED', tri_count(a), tri_count(b), len(B), 'bones')
