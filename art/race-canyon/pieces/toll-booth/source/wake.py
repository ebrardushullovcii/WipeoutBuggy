"""The guard's clips at 30 frames a second: Toll_Sleep, a loop, and Toll_Wake, which starts and ends in the first frame of Toll_Sleep."""
from base import *
from guard import *

SLEEP, WAKE = 91, 211; w = lambda x: sin(tau * x)
MIX = lambda a, b, k: tuple(p + (q - p) * k for p, q in zip(a, b))
NAP = dict(R=(-62, 30, 4, 62), L=(-62, 30, 4, 62)); ATTENTION = (-78, 6, 6, 8); SALUTE = (4, 12, 128, 6); FRIGHT = (52, 6, 24, 0)


def make(rig):
    def nap(t, k=1.):
        """Sitting, head on his chest. t: 0 to 1 is one breath. k: how deep he sleeps, 0 is sitting upright."""
        br = .5 - .5 * cos(tau * t); H = body(rig, .30, -.24, 0, 0, 0, 13 * k - 3 * br, 4 * k, squash=1 + .035 * br)
        for s, j in (('L', 1), ('R', -1)): leg(rig, H, s, j * .55, -.98, 0, -14 - (4 * br if j > 0 else 0)); arm(rig, s, *NAP[s][:3], NAP[s][3] - 2 * br)
        move(rig, 'head', turn=(('X', 24 * k - 6 * br), ('Y', 11 * k), ('Z', -8 * k))); move(rig, 'cap', turn=(('Y', 9 * k), ('X', 9 * k)), shift=(.03 * k, -.10 * k, -.02 * k)); face(rig, 0, 0, -.03, (.6 + .35 * br, 1, .35 + .5 * br)); return br
    def zeds(t, k=1.):
        for i in range(3): q = (t + i / 3) % 1; g = ease(q * 5) * ease((1 - q) * 4) * k; move(rig, 'z%d' % (i + 1), size=max(GONE, g * (.55 + .85 * q)), shift=(.9 * q + .28 * w(q * 1.5), 0, 2.5 * q), turn=(('Y', 14 * w(q * 1.5 + .2)),))
    def bubble(k): move(rig, 'bubble', size=max(GONE, k))
    def sleep(f):
        t = (f - 1) / (SLEEP - 1); br = nap(2 * t); zeds(t); bubble(.30 + .85 * br); move(rig, 'scrap', size=GONE)
    clip(rig, 'Toll_Sleep', SLEEP, sleep, 2)

    def wake(f):
        # 1 bang, the bubble bursts. 5 to 17 in the air. 17 to 27 turns round, the wrong way. 30 salute. 64 the paper bursts behind him. 130 the eyes close, 172 he sits
        if f >= 150:                                    # back to the stool, half asleep already
            k = ease((f - 176) / 14); q = ease((f - 150) / 24); nap(ease((f - 180) / 31) * 2 if f > 180 else 0., k); turn = 180 + 180 * q; hop = .16 * abs(sin(pi * q * 3)) * (q < 1)
            down = .30 * ease((f - 168) / 10) + .06 * spring(f, 178, .7, 5) * (f >= 178); H = body(rig, down - hop * .5, -.24 * ease((f - 166) / 10) - .34 * sin(pi * q), turn, 6 * sin(pi * lin(f, 164, 182)), 7 * sin(pi * q * 3) * (1 - q), 13 * k, 4 * k)
            for s, j in (('L', 1), ('R', -1)):
                a = radians(turn); sit = ease((f - 170) / 12); x, y = j * (.42 + .13 * sit), -.98 * sit; c = (cos(a), sin(a)); fx, fy = x * c[0] - y * c[1], x * c[1] + y * c[0]; up = .22 * max(0, sin(pi * q * 3 + (0 if j > 0 else pi))) * (q < 1); leg(rig, H, s, fx, fy + .34 * sin(pi * q) * 1., up, -14 * sit)
                arm(rig, s, *MIX(SALUTE if s == 'R' else ATTENTION, NAP[s], ease((f - (196 if s == 'R' else 168)) / 10)))
            g = ease((f - 172) / 16); move(rig, 'head', turn=(('X', 24 * g + 10 * (1 - g)), ('Y', 11 * g), ('Z', -8 * g))); move(rig, 'cap', turn=(('Y', 9 * g), ('X', 9 * g)), shift=(.03 * g, -.10 * g, -.02 * g)); face(rig, 0, 0, -.03, (.6, 1, .35))
            move(rig, 'sign', turn=(('X', 180 * (1 - ease((f - 182) / 10)) + 10 * spring(f, 192, .8, 5) * (f >= 192)),)); zeds(0, ease((f - 196) / 14)); bubble(.30 * ease((f - 198) / 12)); scrap(f); return
        up = 1.45 * sin(pi * lin(f, 4, 17)); land = spring(f, 17, .7, 5) * (f >= 17); q = ease((f - 3) / 7); turn = 180 * ease((f - 8) / 17) + 9 * spring(f, 25, .8, 5) * (f >= 25); droop = ease((f - 112) / 26); sway_ = 5 * sin((f - 112) * .13) * droop
        crouch = .30 * (1 - q) + .20 * land + .06 * droop; H = body(rig, crouch - up, -.24 * (1 - q) - .34 * q, turn, 0, sway_, (13 * (1 - q) - 9 * q * (1 - .8 * droop)) - 4 * land + 9 * droop, 0, squash=1 + .14 * sin(pi * lin(f, 4, 14)) - .12 * land + .025 * (f > 30) * (1 - droop)); a = radians(turn); c = (cos(a), sin(a)); air = clamp(up * 2)
        for s, j in (('L', 1), ('R', -1)): x, y = j * (.55 - .13 * q + .25 * air), -.98 * (1 - q) + .25 * j * air; leg(rig, H, s, x * c[0] - y * c[1], x * c[1] + y * c[0] + .34 * q, max(0, up - .12), -14 * (1 - q) + 25 * air)
        fr = ease((f - 2) / 5); snap = ease((f - 25) / 5); shake = 5 * sin(f * 2.4) * (4 < f < 22); arm(rig, 'R', *[v + (shake if i == 0 else 0) for i, v in enumerate(MIX(MIX(NAP['R'], FRIGHT, fr), SALUTE, snap))]); arm(rig, 'L', *[v - (shake if i == 0 else 0) for i, v in enumerate(MIX(MIX(NAP['L'], FRIGHT, fr), ATTENTION, snap))]) if f < 112 else arm(rig, 'L', *ATTENTION)
        jolt = spring(f, HIT + 1, .9, 6) * (f > HIT); move(rig, 'head', turn=(('X', 24 * (1 - q) - 8 * snap * (1 - droop) + 10 * droop + 6 * max(0, sin((f - 112) * .26)) * droop - 5 * jolt), ('Y', 11 * (1 - q)), ('Z', -8 * (1 - q))))
        off = 1.5 * sin(pi * lin(f, 5, 25)); move(rig, 'cap', shift=(.03 * (1 - q), -.10 * (1 - q), off + .10 * spring(f, 25, .9, 4) * (f >= 25) + .10 * max(0, jolt)), turn=(('Y', 9 * (1 - q) + 360 * lin(f, 5, 25) * (f < 25)), ('X', 9 * (1 - q))))
        lids = keys(f, ((1, 0), (4, 1.1), (100, 1.0), (116, .55), (122, .75), (136, 0))); face(rig, lids, 12 * sin((f - HIT) * .5) * lin(f, HIT, HIT + 4) * (1 - lin(f, 88, 98)), keys(f, ((1, -.03), (5, .16), (28, .16), (34, .06), (HIT, .06), (HIT + 4, .13), (110, .08), (136, -.03))), (keys(f, ((1, .6), (5, 1.25), (22, 1.2), (28, .55), (150, .6))), 1, keys(f, ((1, .35), (5, 1.7), (22, 1.5), (28, .25), (150, .35)))))
        s_ = 180 * ease((f - 8) / 9) + 14 * spring(f, 17, .8, 6) * (f >= 17); move(rig, 'sign', turn=(('X', s_),)); zeds(0, 1 - lin(f, 1, 4)); bubble(.30 * (1 - lin(f, 1, 2)) + (1.5 if f == 2 else 0)); scrap(f)
    def scrap(f):
        """One piece of the barrier comes down on his cap and stays there, until he sits down."""
        land = 108; b = rig.pose.bones; up = at0(0, 0, 0)
        if f < HIT + 14 or f > 176: move(rig, 'scrap', size=GONE); return
        bpy.context.view_layer.update(); D = lambda n: b[n].matrix @ b[n].bone.matrix_local.inverted(); top = D('cap') @ at0(.05, .05, NECK + 2.0); n = b['scrap']; Rm = n.bone.matrix_local
        if f < land: q = (f - HIT - 14) / (land - HIT - 14); p = top + V((1.5 * sin(q * 9) * (1 - q), .8 * sin(q * 7) * (1 - q), 3.6 * (1 - q))); M = Matrix.Translation(p) @ rot('Y', 38 * cos(q * 9) * (1 - q)) @ rot('Z', 200 * q) @ scale(ease(q * 6)) @ Matrix.Translation(-up)
        else: C = D('cap').to_quaternion().to_matrix().to_4x4(); k = ease((f - 160) / 10); M = Matrix.Translation(top + V((1.4 * k, .5 * k, -3.6 * k * k))) @ C @ rot('Z', 200) @ scale(max(GONE, 1 - lin(f, 168, 176))) @ Matrix.Translation(-up)
        n.matrix_basis = Rm.inverted() @ M @ Rm
    clip(rig, 'Toll_Wake', WAKE, wake, 1)
