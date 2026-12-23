"""Every clip of the two coaches. pose(clip, seconds) gives the local matrix of each part that moves.
A clip is a list of keys. R is her hand and L is his, both as places on the tower in metres. Everything else is in degrees, or from 0 to 1."""
from math import *

import bpy
from mathutils import Euler, Matrix, Quaternion
from mathutils import Vector as V

M = {}                                                       # filled by build.py
TINY = .001; no = (0, 0, 0)
RX = lambda a: Matrix.Rotation(radians(a), 4, 'X'); RY = lambda a: Matrix.Rotation(radians(a), 4, 'Y'); RZ = lambda a: Matrix.Rotation(radians(a), 4, 'Z')
rot = lambda x=0, y=0, z=0: Euler((radians(x), radians(y), radians(z))).to_quaternion()
# apart: how far both heads lean away from each other. lift and fold are her ears
BASE = dict(torso=no, hop=0., apart=0., her=no, his=no, jaw=0., cone=0., hlid=0., mlid=0., hbrow=0., mbrow=0., hlook=no, mlook=no, earl=-24., earr=0., tail=0., R=None, L=None, rcard=0., lcard=0., kid=no, kidhead=no, kidz=0., flip=0., towel=0., wave=0., band=0.)
HAND = {'KK_': 'R', 'MV_': 'L'}
OUT_R, OUT_L = V((-11.2, -2.0, 17.0)), V((11.2, -2.0, 17.0)); CARD_R, CARD_L = V((-9.2, -3.0, 20.0)), V((9.5, -3.0, 20.0)); LOW_R, LOW_L = V((-7.9, -5.0, 13.3)), V((7.9, -5.0, 13.3))


def K(t, *keys):
    """soft steps between (time, value)"""
    if t <= keys[0][0]: return keys[0][1]
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t <= b: k = (t - a) / (b - a); k = k * k * (3 - 2 * k); return u * (1 - k) + v * k
    return keys[-1][1]


def talk(t0, t1, her=0., his=0.):
    """her jaw and his cone while they talk, no two words the same"""
    k = []; i = 0; t = t0
    while t < t1 - .05:
        d = {}
        if her: d['jaw'] = her * (.55 + .45 * sin(i * 2.4 + 1)) if i % 2 == 0 else -2.
        if his: d['cone'] = his * (.55 + .45 * sin(i * 2.1 + 2)) if i % 2 == 0 else -.08
        k.append((round(t, 3), d)); t += .24 * (.42 + .16 * (i * 7 % 3)); i += 1
    return k + [(t1, {**({'jaw': 0} if her else {}), **({'cone': 0} if his else {})})]


def table():
    a = lambda *q: q; r, l = M['rest_hand']['KK_'], M['rest_hand']['MV_']; near = lambda p, *d: V(p) + V(d)
    blink = lambda t, *who: [(t - .08, {w: 0 for w in who}), (t, {w: 1 for w in who}), (t + .12, {w: 0 for w in who})]
    down = dict(torso=a(9, 0, 0), apart=-5.4, her=a(13, 0, 6), his=a(11, 0, -5), hlid=1., mlid=.95, hbrow=-.05, mbrow=-.10, jaw=11, cone=.16, earl=30, earr=62, R=LOW_R, L=LOW_L, tail=-3, kidz=-.10, kidhead=a(6, 0, 0))
    return {
        'Idle': dict(loop=True, hands=[(0, 'R', 'Fist'), (2.0, 'R', 'Open'), (2.95, 'R', 'Fist'), (0, 'L', 'Thumb'), (4.7, 'L', 'Point'), (5.6, 'L', 'Thumb')], keys=talk(.35, 2.6, her=9) + talk(2.9, 4.6, his=.24) + blink(.25, 'mlid') + blink(3.3, 'hlid') + blink(5.6, 'hlid', 'mlid') + [
            (0, dict(torso=a(0, 0, 0), her=a(0, 0, 0), his=a(0, 0, 0))), (.6, dict(her=a(3, 0, 16), hlook=a(0, 0, 18), his=a(-2, 0, 0), kidhead=a(0, 0, -16), torso=a(1, 0, 1.5), hbrow=.10, earr=-8)), (1.5, dict(torso=a(-.8, 0, 2), his=a(2, 0, -10), mlook=a(0, 0, -20), mbrow=.08)), (2.0, dict(R=near(r, -.6, -1.0, 1.6), her=a(-2, 0, 18))),
            (2.4, dict(R=near(r, -.9, -1.2, 2.6), her=a(3, 0, 17), hlook=a(0, 0, 20))), (2.7, dict(R=near(r, -.6, -.8, 1.2))), (3.0, dict(R=r, her=a(0, 0, 6), hlook=a(6, 0, 10), hbrow=0, kidhead=a(0, 0, 16), his=a(-3, 0, -15), torso=a(1, 0, -1.5), L=l)), (3.4, dict(L=near(l, .3, -.4, 1.1), mbrow=.16, earr=0)), (3.8, dict(L=near(l, 0, 0, .1), his=a(3, 0, -13))),
            (4.2, dict(L=near(l, .3, -.4, 1.0), torso=a(-.8, 0, -2), her=a(5, 0, -6), hlook=a(-22, 0, 0))), (4.7, dict(his=a(-4, 0, -6), mlook=a(0, 0, 0), kidhead=a(-4, 0, 0), L=near(l, .6, -.3, .6))), (5.1, dict(hlook=a(0, 0, -6), her=a(2, 0, -14), his=a(-5, 0, 12), mbrow=.05, L=near(l, .4, -.2, 1.0))), (6., dict(torso=a(0, 0, 0), L=l))]),
        'Orders': dict(loop=False, hands=[(0, 'R', 'Fist'), (.42, 'R', 'Point'), (2.75, 'R', 'Fist'), (0, 'L', 'Thumb'), (.42, 'L', 'Point'), (2.75, 'L', 'Thumb')], keys=[
            (0, {}), (.32, dict(torso=a(-5, 0, 0), apart=-2.5, her=a(-9, 0, 4), his=a(-9, 0, -4), jaw=-2, cone=-.14, hlid=.3, mlid=.4, R=near(r, 1.0, -1.6, 3.6), L=near(l, -1.0, .0, .4), earr=-14, hop=.12)),
            (.55, dict(torso=a(6, 0, 0), apart=10.5, her=a(7, 0, -26), his=a(5, 0, 24), jaw=19, cone=.36, hlid=0, mlid=0, hbrow=-.10, mbrow=.18, R=OUT_R, L=OUT_L, earr=10, earl=-34, hop=0, kidhead=a(8, 0, 0), kidz=-.12, tail=6))]
            + [(round(.62 + .075 * i, 3), dict(jaw=(17 if i % 2 else 11) + 2 * sin(i * 2.3), cone=.36 if i % 2 else .16, apart=10.5 + .7 * sin(i * 2.6), R=OUT_R + V((.10 * sin(i * 2.9), 0, .22 * sin(i * 2.1))), L=OUT_L + V((.10 * sin(i * 2.4), 0, .22 * sin(i * 1.9))))) for i in range(10)] + [
            (1.45, dict(torso=a(4, 0, 0), apart=9, jaw=4, cone=.02, her=a(9, 0, -8), his=a(8, 0, 8), hbrow=.10, mbrow=.2, hlook=a(16, 0, 0), mlook=a(16, 0, 0), R=OUT_R + V((.6, .1, -.6)), L=OUT_L + V((-.6, .1, -.6)))), (1.86, dict(apart=9.5, her=a(10, 0, 2), his=a(9, 0, -2), earr=-10, kidz=-.05, kidhead=a(-6, 0, 0))),
            (2.0, dict(apart=-6.0, her=a(4, 0, 4), his=a(3, 0, -4), jaw=13, cone=.30, hlid=1, mlid=1, earr=34, earl=8, band=1, torso=a(1, 0, 0), hop=0, R=OUT_R + V((2.2, -.6, -1.4)), L=OUT_L + V((-2.2, -.6, -1.4)))), (2.10, dict(apart=2.4, band=-.5, hop=.25)), (2.22, dict(apart=-1.2, band=.3, hlid=.55, mlid=.45, hop=0)), (2.36, dict(apart=.5, band=0, jaw=3, cone=0)),
            (2.6, dict(her=a(3, 0, 14), his=a(2, 0, -14), hlook=a(0, 0, 14), mlook=a(0, 0, -14), hlid=.2, mlid=.1, hbrow=.05, mbrow=.05)), (3.2, dict(R=r, L=l))]),
        'Score': dict(loop=False, hands=[(0, 'R', 'Fist'), (0, 'L', 'Thumb'), (.28, 'L', 'Fist'), (3.75, 'L', 'Thumb')], keys=[
            (0, {}), (.3, dict(torso=a(7, 0, 0), her=a(3, 0, 0), his=a(3, 0, 0), R=near(r, -.6, -1.5, -.2), L=near(l, -.4, -.2, -2.6), rcard=0, lcard=0, hlid=.3, mlid=.3)), (.34, dict(rcard=.2, lcard=.2)), (.62, dict(rcard=1, lcard=1, R=CARD_R + V((0, 0, .45)), L=CARD_L + V((0, 0, .45)), torso=a(-5, 0, 0), her=a(-7, 0, -4), his=a(-7, 0, 4), jaw=17, cone=.34, hlid=0, mlid=0, hbrow=.10, mbrow=.22, earr=-14, hop=.35, apart=3)),
            (.76, dict(R=CARD_R, L=CARD_L, hop=0, torso=a(-2, 0, 0), apart=0)), (.95, dict(jaw=3, cone=0, flip=0, kid=a(-3, 0, 0), kidhead=a(-8, 0, 0))), (1.32, dict(flip=196, kidhead=a(6, 0, 0))), (1.45, dict(flip=174)), (1.56, dict(flip=180, kid=no, kidhead=a(0, 0, 0))), (1.6, dict(her=a(-3, 0, 0), his=a(-4, 0, 0), hlook=no, mlook=no)),
            (2.0, dict(her=a(2, 0, 20), his=a(1, 0, -20), hlook=a(-8, 0, 24), mlook=a(-10, 0, -24), hbrow=-.06, mbrow=.08, hlid=.25)), (2.6, dict(her=a(3, 0, 21), his=a(2, 0, -21), hlid=.45, mlid=.35, jaw=2, kidhead=a(0, 0, 10))), (2.95, dict(her=a(-4, 0, -18), his=a(-4, 0, 18), hlook=a(0, 0, -10), mlook=a(0, 0, 10), hlid=.8, mlid=.8, apart=3.5, jaw=9, cone=.2, kidhead=a(0, 0, -10))), (3.3, dict(R=CARD_R, L=CARD_L, rcard=1, lcard=1, jaw=0, cone=0, kidhead=no, flip=180, apart=2)),
            (3.65, dict(rcard=.2, lcard=.2, R=near(r, -.5, -1.2, .3), L=near(l, -.2, 0, -1.6))), (3.69, dict(rcard=0, lcard=0)), (3.75, dict(flip=370)), (3.88, dict(flip=355)), (4.0, dict(flip=360)), (4.2, dict(flip=360, R=r, L=l))]),
        'Blame': dict(loop=False, hands=[(0, 'R', 'Fist'), (.2, 'R', 'Point'), (1.6, 'R', 'Fist'), (0, 'L', 'Thumb'), (.2, 'L', 'Point'), (1.6, 'L', 'Thumb')], keys=[
            (0, {}), (.16, dict(torso=a(-5, 0, 0), her=a(-8, 0, 0), his=a(-8, 0, 0), hlid=0, mlid=0, hbrow=.16, mbrow=.24, jaw=8, cone=.2, earr=-14)), (.42, dict(torso=a(3, 0, 0), R=V((-3.5, -5.4, 17.0)), L=V((3.7, -5.4, 16.6)), her=a(3, 0, 19), his=a(3, 0, -22), hlook=a(0, 0, 18), mlook=a(0, 0, -18), kidz=-.25, kidhead=a(8, 0, 0)))] + talk(.45, 1.35, her=15, his=.32) + [
            (.8, dict(R=V((-3.8, -5.4, 17.3)), L=V((3.9, -5.4, 16.8)), apart=1.5)), (1.1, dict(R=V((-3.4, -5.5, 16.9)), L=V((3.7, -5.4, 16.5)), apart=.4)), (1.35, dict(her=a(3, 0, 18), his=a(3, 0, -21), hbrow=0, mbrow=0)), (2., dict(R=r, L=l))]),
        'KnockedOut': dict(loop=False, hands=[(0, 'R', 'Fist'), (.5, 'R', 'Open'), (0, 'L', 'Thumb'), (.5, 'L', 'Fist')], keys=[
            (0, {}), (.18, dict(torso=a(-6, 0, 0), her=a(-12, 0, -8), his=a(-12, 0, 8), apart=5, jaw=15, cone=.32, hbrow=.16, mbrow=.22, earr=-20)), (.8, dict(torso=a(3, 0, 0), her=a(6, 0, 10), his=a(4, 0, 12), apart=3, hlid=.5, mlid=.4, hlook=a(-20, 0, 20), mlook=a(-20, 0, -20), R=near(LOW_R, -.6, .4, 1.4), L=near(LOW_L, .6, .4, 1.4), cone=.05, jaw=5, earr=30, hbrow=.05)),
            (1.25, dict(torso=a(4, 0, 2), her=a(2, 0, -8), his=a(5, 0, -10), apart=5, hlid=.35, mlid=.6, cone=.18)), (1.6, {**down, 'band': 1, 'kidhead': a(-8, 0, 0)}), (1.75, dict(apart=-4.0, band=-.3)), (1.95, dict(apart=-5.4, band=0)), (2.3, dict(kidhead=a(-4, 0, 12), towel=0, kidz=-.10, wave=0)), (2.31, dict(towel=.05)), (2.65, dict(towel=1.12, wave=-14)), (2.8, dict(towel=1)), (3.0, dict(wave=16)), (3.35, dict(wave=-14)), (3.7, dict(wave=13)), (4.05, dict(wave=-9)), (4.4, dict(wave=5)), (5., {**down, 'towel': 1, 'wave': 0, 'band': 0, 'hlook': no, 'mlook': no})]),
        'Revive': dict(loop=False, hands=[(0, 'R', 'Open'), (0, 'L', 'Fist'), (.3, 'R', 'Fist'), (.8, 'L', 'Thumb')], keys=[
            (0, {**down, 'towel': 1}), (.12, dict(towel=1, torso=a(11, 0, 0))), (.34, dict(torso=a(-7, 0, 0), her=a(-12, 0, -6), his=a(-12, 0, 6), apart=6, hlid=0, mlid=0, hbrow=.18, mbrow=.26, jaw=18, cone=.36, earr=-20, earl=-34, hop=.8, towel=.05, kidz=.05, R=near(r, -.8, -1.0, 4.2), L=near(l, 1.0, -.2, 3.2), kidhead=a(-10, 0, 0))), (.36, dict(towel=0)), (.55, dict(hop=0, apart=-2)), (.75, dict(apart=1, torso=a(3, 0, 0))), (1.3, dict(R=r, L=l))]),
    }


def merged(keys):
    """keys with the same time become one, in order"""
    d = {}
    for t, k in keys: d.setdefault(round(t, 4), {}).update(k)
    return sorted(d.items())


def at_time(k, t):
    if t <= k[0][0]: return k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: q = (t - a) / (b - a); q = q * q * (3 - 2 * q); return V(x).lerp(V(y), q) if isinstance(x, (tuple, V)) else x + (y - x) * q
    return k[-1][1]


def state(clip, t):
    keys = M['keys'].setdefault(clip, merged(table()[clip]['keys'])); S = {}
    for ch, v0 in M['base'].items():
        k = [(q, d[ch]) for q, d in keys if ch in d]
        if not k: S[ch] = v0; continue
        if k[0][0] > keys[0][0]: k = [(keys[0][0], v0)] + k
        if ch not in keys[-1][1]: k.append((keys[-1][0], v0))
        S[ch] = at_time(k, t)
    return S


def shape(clip, side, t):
    s = None
    for q, h, name in table()[clip]['hands'] if clip in M['shapes'] else ():
        if h == side and t >= q - 1e-4: s = name
    return s


def setup(m):
    M.clear(); M.update(m); c = M['coach']; P = M['P']; M['POSE'] = c['POSE']; M['rest_hand'] = {p: V(c['POSE'][p][2]) for p in HAND}; M['keys'] = {}; M['base'] = {**BASE, 'R': M['rest_hand']['KK_'], 'L': M['rest_hand']['MV_']}; M['shapes'] = set(table())
    M['rest'] = {n: o.matrix_basis.copy() for n, o in P.items()}; bpy.context.view_layer.update(); M['pivot'] = {n: V(o['pivot']) for n, o in P.items() if 'pivot' in o}
    a, b = c['band_at']; M['fore'] = a - M['pivot']['KK_Head'], b - M['pivot']['MV_Head']; M['fore_rest'] = (b - a).length
    for n, x in pose('Idle', 0).items(): P[n].matrix_basis = x        # stands still in the first step of Idle
    M['rest'] = {n: o.matrix_basis.copy() for n, o in P.items()}; bpy.context.view_layer.update()


def world(name, local):
    o = M['P'][name]; m = local.get(name, M['rest'][name]); return world(o.parent.name, local) @ m if o.parent else m


def arm(pre, target, clip, t, o):
    n = HAND[pre]; S, E, H, pole = (V(q) for q in M['POSE'][pre]); c = M['coach']; E2 = c['ik'](S, target, c['UP'], c['LOW'], pole); w0, w1 = (H - E).normalized(), (V(target) - E2).normalized(); q1 = (E - S).rotation_difference(E2 - S); q2 = w0.rotation_difference(w1); r = M['rest']
    for part, q in (('UpArm_', q1), ('Forearm_', q1.inverted() @ q2)): k = pre + part + n; o[k] = Matrix.Translation(r[k].translation) @ q.to_matrix().to_4x4()
    want = shape(clip, n, t) or c['SETS_'][pre][0].capitalize()
    for s in c['SETS_'][pre]: k = pre + 'Hand_%s_%s' % (n, s.capitalize()); o[k] = Matrix.Translation(r[k].translation) @ Matrix.Scale(1 if s.capitalize() == want else TINY, 4)
    return E2 + w1 * c['LOW']


def road(clip, t):
    """two arrows that push towards the middle, then BONK"""
    o = {}
    for n, s in (('GB_Arrow_Left', 1), ('GB_Arrow_Right', -1)):
        k = K(t, (0, TINY), (.22, 1.12), (.34, 1), (1.30, 1), (1.45, TINY)); x = 1.1 * abs(sin(pi * t / .36)) * K(t, (.2, 0), (.4, 1), (1.1, 1), (1.3, 0)) - 1.5 * K(t, (1.15, 0), (1.45, 1)); o[n] = Matrix.Translation((s * x, 0, 0)) @ Matrix.Scale(k, 4)
    k = K(t, (1.40, TINY), (1.56, 1.25), (1.68, .92), (1.80, 1.04), (1.92, 1), (2.45, 1), (2.6, TINY)); o['GB_Bonk'] = Matrix.Translation(M['rest']['GB_Bonk'].translation if 'rest' in M else (0, 0, 4.4)) @ RY(9 * sin(t * 26) * K(t, (1.5, 1), (2.1, 0))) @ Matrix.Scale(k, 4); return o


# name: seconds, loop, what happens
CLIPS = {
    'Idle': (6., True, 'She tells him what was wrong with it, he tells her that it was perfect. They look away from each other, and the kid looks at whoever is talking'),
    'Orders': (3.2, False, 'The attack. She shouts LEFT, he shouts RIGHT, and the band stretches between them. When the crowd crashes, it pulls their heads together too'),
    'Score': (4.2, False, 'After your jump. Both hold up a card, the kid does the sum, and then they see what the other one gave'),
    'Blame': (2., False, 'When something hits them. Each points at the other'),
    'KnockedOut': (5., False, 'Head against head, and the kid throws in the towel. They stay in the last pose'),
    'Revive': (1.3, False, 'Up again, starts where KnockedOut ends'),
}
ROAD = {'RoadOrders': (2.6, False, 'For the road, together with Orders. The arrows push from both sides, BONK pops up at 1.45 s')}
EVENTS = {'Orders': {'breathe_in': .05, 'shout': .55, 'road_orders': .55, 'bonk': 2.0, 'pile_flies_back': 2.15}, 'Score': {'show_cards': .34, 'cards_up': .62, 'flip': .95, 'sixteen': 1.32, 'hmpf': 2.95, 'hide_cards': 3.69, 'flip_back': 3.35}, 'Blame': {'your_fault': .42},
    'KnockedOut': {'heads_together': 1.6, 'towel': 2.31}, 'Revive': {'again': .34, 'towel_gone': .36}, 'RoadOrders': {'arrows': 0, 'bonk': 1.45}, 'Idle': {'she_talks': .35, 'he_talks': 2.9}}


def pose(clip, t):
    if clip in ROAD: return road(clip, t)
    T, loop, _ = CLIPS[clip]; t = t % T if loop else max(0, min(t, T)); S = state(clip, t); P, r, o = M['P'], M['rest'], {}; at = lambda n, d=no: Matrix.Translation(r[n].translation + V(d)); turn = lambda n, q, d=no: at(n, d) @ q.to_matrix().to_4x4()
    b = sin(tau * t / 3) if loop else 0; o['GB_Torso'] = turn('GB_Torso', rot(*(V(S['torso']) + V((.5 * b, 0, 0)))), (0, 0, S['hop']))
    o['KK_Head'] = turn('KK_Head', rot(0, -S['apart']) @ rot(*S['her'])); o['MV_Head'] = turn('MV_Head', rot(0, S['apart']) @ rot(*S['his']))
    o['KK_Jaw'] = turn('KK_Jaw', rot(S['jaw'])); o['MV_Cone'] = at('MV_Cone', (0, -S['cone'] * 1.24, 0))
    for n in 'LR':
        o['KK_Lid_' + n] = turn('KK_Lid_' + n, rot(68 * S['hlid'])); o['MV_Lid_' + n] = turn('MV_Lid_' + n, rot(76 * S['mlid'])); o['KK_Brow_' + n] = at('KK_Brow_' + n, (0, 0, S['hbrow'] * 2.16)); o['MV_Brow_' + n] = at('MV_Brow_' + n, (0, 0, S['mbrow'] * 1.6))
        o['KK_Eye_' + n] = turn('KK_Eye_' + n, rot(*S['hlook'])); o['MV_Eye_' + n] = turn('MV_Eye_' + n, rot(*S['mlook']))
    for s, n, a in ((1, 'L', S['earl']), (-1, 'R', S['earr'])): o['KK_Ear_' + n] = turn('KK_Ear_' + n, Quaternion((0, 1, 0), radians(s * a)) @ Quaternion((1, 0, 0), radians(abs(a) * .2)))
    o['KK_Tail'] = turn('KK_Tail', rot(0, 0, S['tail'] + 1.5 * b))
    o['KK_Kid'] = turn('KK_Kid', rot(*S['kid']), (0, 0, S['kidz'] * 1.35)); o['KK_Kid_Head'] = turn('KK_Kid_Head', rot(*S['kidhead'])); o['GB_Board'] = at('GB_Board') @ RX(-S['flip']); o['GB_Towel'] = at('GB_Towel') @ RY(S['wave']) @ Matrix.Scale(max(TINY, S['towel']), 4)
    for pre, ch, k in (('KK_', 'R', S['rcard']), ('MV_', 'L', S['lcard'])):
        h = arm(pre, S[ch], clip, t, o); n = pre + 'Card'; o[n] = Matrix.Translation(h - M['pivot']['GB_Torso'] + V((0, -.1, 0))) @ RY((-1 if ch == 'R' else 1) * (4 + 22 * (1 - min(1, k)))) @ Matrix.Scale(max(TINY, k), 4)
    a, c = o['KK_Head'] @ M['fore'][0], o['MV_Head'] @ M['fore'][1]; x = (c - a).normalized(); z = (o['KK_Head'].to_3x3() @ V((0, 0, 1)) + o['MV_Head'].to_3x3() @ V((0, 0, 1))).normalized(); y = z.cross(x).normalized(); z = x.cross(y); L = (c - a).length / M['fore_rest']      # the band holds both foreheads, however far they are apart
    wide = 1 + (L - 1) * .62; m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = (a + c) / 2 + V((0, 0, .10 * S['band'])); o['GB_Band'] = m @ Matrix.Diagonal((wide, 1 + .05 * S['band'], 1 - .22 * (wide - 1) / .15 + .22 * S['band'] if wide > 1 else 1 + .22 * S['band'], 1)); return o


def export():
    """clips for the game: place, turn (x y z w) and size of every moving part inside its parent, in Blender's axes. One value means it never changes"""
    d = dict(axes='Blender: Z up, front -Y, metres. rot is x y z w', clips={})
    for c, row in {**CLIPS, **ROAD}.items():
        T, loop, about = row; fps = 30; n = round(T * fps); fr = [pose(c, 0 if loop and i == n else i / fps) for i in range(n + 1)]; parts = {}
        for k in fr[0]:
            L = [f[k].decompose() for f in fr]; qs = []
            for _, q, _ in L: qs.append(-q if qs and q.dot(qs[-1]) < 0 else q)
            e = dict(loc=[[round(v, 3) for v in l] for l, _, _ in L], rot=[[round(v, 4) for v in (q.x, q.y, q.z, q.w)] for q in qs], size=[[round(v, 3) for v in s] for _, _, s in L])
            for x in e: e[x] = e[x][:1] if all(v == e[x][0] for v in e[x]) else e[x]
            if e['size'] == [[1, 1, 1]]: del e['size']
            parts[k] = e
        d['clips'][c] = dict(seconds=T, fps=fps, loop=loop, about=about, events=EVENTS.get(c, {}), parts=parts)
    return d
