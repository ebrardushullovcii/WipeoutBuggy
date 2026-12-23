"""blender -b -P rig.py -- raw|final [frames...]   Skeleton and clips. final also writes whale.blend and whale.glb.
Every clip comes from one timeline at 30 fps: it lands at frame 30, exactly 1.0 s in."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from whale import BONES, STUCK, C, PEG, HINGE, E, bottom
from anim import Track, rot, ease, bump, use
import anim, math
HIT, PLUG, CROUCH, UP, END = 30, 66, 88, 97, 156
piv = {n: V(b[0]) for n, b in BONES.items()}; ex = math.exp
RIGID = [n for n in BONES if n[:3] in ('eye', 'lid', 'bro', 'che', 'jaw', 'fli', 'tai') and BONES[n][2] == 'whale']


def spring(t, per=11, tau_=8): return 0 if t < 0 else ex(-t / tau_) * cos(tau * (t - 1.4) / per) if t > 1.4 else ease(t / 1.4) * .84
SQ = Track(q=[(0, -.18), (24, -.2), (HIT - 1, -.3), (HIT, -.05)])
def squash(f):
    if f < HIT: return SQ('q', f)
    q = 1.12 * spring(f - HIT) + .06 * sin(f * .35) * (HIT + 26 < f < CROUCH)
    return q + Track(q=[(CROUCH - 6, 0), (UP - 4, .78), (UP - 1, .8), (UP + 3, -.42, 'out'), (UP + 12, -.12), (END, -.1)])('q', f)


def pose(f, fall=False):
    """Whale at frame f of the whole drop. fall=True holds the falling pose in place, looping every 12 frames."""
    t = f - HIT; w = {'root': Matrix()}; dz, dx, dy = [k * squash(f - l) for k, l in ((-2.3, 0), (1.55, 1.2), (1.25, 2.4))]
    fl = 1 - ease((f - 26) / 4); air = ease((f - UP) / 6); th = tau * f / 12
    k = Track(z=[(0, 44), (HIT, 0, 'fall'), (HIT + 5, 0), (HIT + 11, .95, 'out'), (HIT + 17, 0, 'in'), (HIT + 21, .22, 'out'), (HIT + 25, 0, 'in'), (UP, 0), (UP + 4, 4.5, 'l'), (UP + 34, 50, 'out')] if 0 else [(HIT, 0), (HIT + 5, 0), (HIT + 11, .95, 'out'), (HIT + 17, 0, 'in'), (HIT + 21, .22, 'out'), (HIT + 25, 0, 'in'), (UP, 0), (UP + 5, 5.5, 'l'), (UP + 32, 52, 'l')],
              rx=[(0, -10), (24, -7), (HIT, 0), (HIT + 8, -5), (HIT + 15, 3), (HIT + 24, 0), (CROUCH, 0), (UP - 2, 4), (UP + 5, -34, 'out'), (UP + 22, -66), (END, -70)],
              rz=[(UP, 0), (UP + 34, 60)], lid=[(0, -38), (17, -40), (24, 60, 'in'), (HIT + 1, 60), (HIT + 3, -52, 'out'), (HIT + 12, -48), (HIT + 20, -12), (PLUG - 1, -10), (PLUG + 1, 56), (PLUG + 4, -44), (PLUG + 7, -20), (CROUCH, -14), (UP - 3, 44), (UP + 3, -46), (END, -30)],
              jaw=[(0, 13), (13, 16), (21, -4), (HIT + 3, -4), (HIT + 8, 30, 'out'), (HIT + 13, 20), (HIT + 20, 7), (PLUG, 8), (PLUG + 1, -3), (PLUG + 5, 12), (PLUG + 11, 17), (CROUCH, 14), (UP - 3, -3), (UP + 2, 26), (END, 20)],
              puff=[(12, 0), (21, 1.05, 'o'), (HIT, 1.15), (HIT + 2, -.15), (PLUG, 0), (PLUG + 2, .75), (PLUG + 8, 0), (CROUCH, 0), (UP - 2, .9), (UP + 2, 0)],
              bz=[(0, .16), (15, .2), (23, -.2), (HIT + 1, -.24), (HIT + 4, .42, 'out'), (HIT + 18, .1), (PLUG, .08), (PLUG + 3, .4), (PLUG + 12, .2), (CROUCH, .1), (UP - 3, -.18), (UP + 3, .35)], bt=[(0, -6), (15, -8), (23, 20), (HIT + 1, 22), (HIT + 4, -14), (HIT + 18, 4), (PLUG + 3, -12), (CROUCH, -4), (UP - 3, 16), (UP + 3, -8)],
              ez=[(PLUG + 6, 0), (PLUG + 9, 24), (PLUG + 13, 24), (PLUG + 17, -24), (CROUCH, -20), (UP - 2, 0)], ex=[(0, 20), (HIT, 16), (HIT + 4, -4), (HIT + 24, 2), (PLUG - 5, -22), (PLUG, -24), (PLUG + 5, 0), (UP, 0), (UP + 6, 16)],
              arm=[(HIT - 2, 10), (HIT + 2, -17, 'in'), (HIT + 8, 26, 'out'), (HIT + 16, -10), (HIT + 23, 0), (PLUG + 4, 0), (PLUG + 10, 40, 'o'), (CROUCH - 3, 36), (UP - 3, 30), (UP + 2, -24, 'in'), (UP + 9, 6)], arm2=[(HIT, 8), (HIT + 4, -20), (HIT + 11, 30), (HIT + 20, -5), (PLUG + 5, 0), (PLUG + 12, 26, 'o'), (UP - 2, 10), (UP + 4, -30), (UP + 12, 0)],
              tail=[(0, 12), (HIT, 14), (HIT + 3, -13, 'in'), (HIT + 10, 22, 'out'), (HIT + 18, -5), (HIT + 26, 0), (CROUCH, 0), (UP - 2, 17), (UP + 3, -20, 'in'), (UP + 10, 0)], fk=[(HIT, 12), (HIT + 4, -26), (HIT + 12, 30), (HIT + 21, -8), (HIT + 28, 0), (UP - 2, 14), (UP + 4, -30), (UP + 11, 0)])
    z = 0 if fall else 44 * (1 - (f / HIT) ** 1.7) if f < HIT else k('z', f); R = rot(k('rx', f) + (2.5 * sin(th) * fl), 5 * sin(th + .6) * fl + 9 * sin(f * .45) * air * .6, k('rz', f))
    W = Matrix.Translation(Z * z) @ about(C, R); w['whale'] = W
    def shift(p):
        t_ = min(1, max(0, (p.z - .2) / 5.4)); low = 1 - .55 * t_; return V((dx * p.x / 3.4 * low, dy * (p.y + 1.2) / 4.8 * low, dz * t_)) if abs(p.y) < 6.5 else V((0, dy, dz * .5))
    ripple = lambda ph: .0 if t < 0 else .16 * ex(-t / 11) * sin(t * 1.25 + ph)
    for n, o in (('back', V((0, 0, dz)) / .4), ('belly_L', V((dx, 0, ripple(0) * 1.6)) / .3), ('belly_R', V((-dx, 0, ripple(2.4) * 1.6)) / .3), ('belly_F', V((0, -dy, ripple(1.2))) / .3), ('belly_B', V((0, dy, ripple(3.4))) / .3)): w[n] = W @ Matrix.Translation(o)
    base = {n: W @ Matrix.Translation(shift(piv[n])) for n in RIGID}; pf = k('puff', f); jit = .05 * sin(f * 2.6) * (HIT - 9 < f < HIT)
    w['jaw'] = base['jaw'] @ about(HINGE, rot(k('jaw', f) + 1.2 * sin(th * 2) * fl))
    for n, s in (('L', 1), ('R', -1)):
        w['cheek_' + n] = base['cheek_' + n] @ Matrix.Translation(V((s * (.95 * pf + jit), -.5 * pf, .12 * pf)))
        w['eye_' + n] = base['eye_' + n] @ about(E(s), rot(k('ex', f), 0, k('ez', f))); w['lid_' + n] = base['lid_' + n] @ about(E(s), rot(k('lid', f)))
        w['brow_' + n] = base['brow_' + n] @ about(piv['brow_' + n], rot(0, -s * k('bt', f), 0), (0, 0, k('bz', f)))
        ph = 0 if s > 0 else .7; swim = 20 * sin(tau * f / 9) * air
        a = k('arm', f) + 24 * sin(th * 2 + ph) * fl + swim + (7 * sin(f * 1.1) if PLUG + 9 < f < CROUCH - 2 else 0); b = k('arm2', f) + 22 * sin(th * 2 + ph - 1.1) * fl + 24 * sin(tau * f / 9 - 1.1) * air
        w['flip1_' + n] = base['flip1_' + n] @ about(piv['flip1_' + n], rot(0, -s * a, -s * 12 * fl)); w['flip2_' + n] = w['flip1_' + n] @ about(piv['flip2_' + n], rot(0, -s * b, 0))
    a = k('tail', f) + 5 * sin(th) * fl + 16 * sin(tau * f / 9) * air; b = k('fk', f) + 10 * sin(th - 1) * fl + 20 * sin(tau * f / 9 - 1) * air
    w['tail1'] = base['tail1'] @ about(piv['tail1'], rot(a)); w['tail2'] = w['tail1'] @ about(piv['tail2'], rot(b * .5)); w['fluke'] = w['tail2'] @ about(piv['fluke'], rot(b * .7))
    # jet and peg
    s_ = Track(jet=[(HIT, .001), (HIT + 2, .7), (HIT + 6, 1.05), (PLUG - 5, .95), (PLUG, .001)])('jet', f); hole = w['back'].copy(); hole = W @ Matrix.Translation(V((0, 0, dz)))
    w['spout'] = hole @ about(PEG, None, (0, 0, 0), s_); w['spout_top'] = w['spout'] @ Matrix.Translation(Z * (Track(h=[(HIT, -2), (HIT + 7, .9, 'out'), (PLUG - 6, -.2), (PLUG, -3)])('h', f) + .35 * sin(f * 1.3)))
    if HIT < f < PLUG: u = (f - HIT) / (PLUG - HIT); w['peg'] = Matrix.Translation(V((.9 * sin(pi * u), 0, 0)) + Z * (30 * u * (1 - u))) @ hole @ about(PEG + Z * .8, rot(0, 360 * 3 * u, 180 * u))
    else: w['peg'] = hole @ about(PEG, rot(0, 0, 180) if f >= PLUG and not fall else None) @ about(PEG, rot(0, 14 * ex(-(f - PLUG) / 5) * sin((f - PLUG) * 1.9) if PLUG <= f < PLUG + 30 else 0, 0))
    # flattened passengers
    for i, (x, y, a) in enumerate(STUCK):
        n = 'stuck_%d' % (i + 1); p = piv[n]; on = W @ Matrix.Translation(shift(p)); go = UP + 5 + 4 * i
        if fall or f <= HIT: w[n] = on @ about(p, None, (0, 0, .2), .001); continue
        if f <= go: j = max(0, f - go + 7) * 2.2; w[n] = on @ about(p, rot(j * sin(f * 2.2), j * cos(f * 2.5), 0)); continue
        g = pose_cache(go)[n]; A = g @ p; q0 = g.to_quaternion(); u = min(1, (f - go) / (END - 6 - go - 3 * (3 - i))); B = V(((-1) ** i * (3.4 + .7 * i), -4.6 + 2.7 * i, .1)); d = 1 - u
        P = A.lerp(B, ease(u)); P.z = B.z + (A.z - B.z) * d ** 1.15; P += V((sin(u * 13 + i), .5 * cos(u * 11), 0)) * 1.5 * d * min(1, u * 5)
        up = (q0.slerp((rot(0, 0, 40 * i) @ rot(180, 0, 0)).to_quaternion(), ease(min(1, u * 2.2)))).to_matrix() @ rot(34 * sin(u * 13 + i + 1.4) * d, 30 * cos(u * 13 + i) * d, 0); w[n] = Matrix.Translation(P) @ up.to_4x4() @ Matrix.Translation(-p)
    return w


_pc = {}
def pose_cache(f):
    if f not in _pc: _pc[f] = pose(f)
    return _pc[f]


def clips(arm):
    sc = ('spout', 'stuck_1', 'stuck_2', 'stuck_3', 'stuck_4'); go = lambda n, a, b, **k: world_clip(arm, BONES, n, b - a, k.get('loop', False), lambda f: pose(a + f), sc)
    world_clip(arm, BONES, 'Whale_Fall_Loop', 12, True, lambda f: pose(12 + (f % 12), True) if 0 else still(f), sc); go('Whale_Drop', 0, END); go('Whale_Flop', HIT, CROUCH); go('Whale_Exit', CROUCH, END)


def still(f):
    """Falling loop: the face stays on its wide-eyed frame, only the flapping moves."""
    global Track_, FREEZE
    p = pose(12 + f % 12, True); q = pose(12, True)
    for n in p:
        if n[:3] in ('jaw', 'che', 'lid', 'bro', 'eye'): p[n] = p['whale'] @ q['whale'].inverted() @ q[n]
    return p


if __name__ == '__main__':
    raw = ARGS[0] == 'raw'; bpy.ops.wm.open_mainfile(filepath=WORK + ('/whale-raw.blend' if raw else '/whale-baked.blend')); S = bpy.context.scene; S.render.fps = 30
    quick_clear(); obs = [o for o in D.objects if o.name.startswith('BF_')]
    if not raw: obs = [join('Whale_Mesh', obs)]
    im = next(i for i in D.images if i.name.startswith('squashed-surfer_color')); new = D.images.load(MAPS + '/squashed-surfer_color.png'); assert tuple(im.size) == tuple(new.size)       # the newest picture of the squashed surfer, without baking the whale again
    px = np.empty(len(new.pixels), F); new.pixels.foreach_get(px); im.pixels.foreach_set(px); im.update(); im.pack(); D.images.remove(new)
    arm = rig('Whale', BONES, obs); clips(arm)
    if raw: bpy.ops.wm.save_as_mainfile(filepath=WORK + '/whale-test.blend')
    else:
        S.frame_start, S.frame_end = 1, END + 1; arm['forward'] = '-Y'; arm['impact_seconds'] = HIT / 30; D.orphans_purge(do_recursive=True); export(ROOT + '/whale.glb', [arm] + obs); use(arm, 'Whale_Drop', 1)
        for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Whale_Drop'
        bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/whale.blend', compress=True); print('WHALE', sum(tri_count(o) for o in obs), 'tris', len(arm.data.bones), 'bones', [len(o.data.materials) for o in obs])
