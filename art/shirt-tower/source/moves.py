"""All of Tank Topps' moves. pose(g, clip, seconds) gives the local matrix of every part that moves, and what to show and hide.
g is what build.py leaves behind. Degrees and metres. pitch + leans forward, roll + leans toward +X, yaw + turns left (seen from above)."""
from mathutils import Vector as V, Matrix, Quaternion
from math import *
import json
FPS = 30; X, Y, Z, O = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), V((0, 0, 0)); tau = 2 * pi


def blend(u, v, k):
    if isinstance(u, tuple): return tuple(blend(a, b, k) for a, b in zip(u, v))
    return u.lerp(v, k) if isinstance(u, V) else u * (1 - k) + v * k


def K(t, *keys, ease=True):
    'the value at time t. keys: (time, value), a value is a number, a vector or a tuple of them'
    if t <= keys[0][0]: return keys[0][1]
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t <= b: k = (t - a) / (b - a); return blend(u, v, k * k * (3 - 2 * k) if ease else k)
    return keys[-1][1]


S = lambda t, f, a=1., p=0.: a * sin(tau * (f * t + p))                            # f times a second
blink = lambda t, *at: max(95 * max(0, 1 - abs(t - a) / .10) for a in at)
swing = lambda t, a, b, f, p=0.: blend(a, b, .5 + .5 * sin(tau * (f * t + p)))
A = lambda w, pole, f, n: (V(w), V(pole), V(f), V(n))                              # wrist, elbow direction, fingers, palm, for the +X arm; the other arm is mirrored
UP = A((3.75, -.5, 11.0), (1, .2, -1), (.10, -.05, 1), (0, -1, .05)); UP2 = A((4.05, -.5, 10.75), (1, .2, -1), (.55, -.05, 1), (0, -1, .05)); UP3 = A((3.45, -.6, 11.2), (1, .2, -1), (-.25, -.05, 1), (0, -1, .05))
GIVE = A((3.35, -2.0, 9.0), (.5, .5, -1), (.35, -1, .45), (-.45, .5, 1)); GIVE2 = A((3.5, -1.8, 9.5), (.6, .5, -1), (.5, -1, .6), (-.45, .5, 1))
HIGH = A((3.0, -.6, 12.2), (1, .1, -.3), (.15, -.05, 1), (0, -1, 0)); HIGH2 = A((3.6, -.8, 11.9), (1, .1, -.4), (.5, -.05, 1), (0, -1, 0)); LOW = A((3.6, -1.9, 7.9), (1, .4, -.2), (.6, -.8, -.3), (0, -.4, -1))
BELLY = A((2.35, -2.75, 8.3), (1, .3, -.2), (-.6, -.5, -.3), (-.7, .6, 0)); EARS = A((3.05, -.7, 11.3), (1, .3, .2), (-.12, -.1, 1), (-1, 0, -.3)); FOLD = A((1.5, -3.0, 9.0), (1, .3, -.4), (-.7, -.6, .1), (-.3, .6, .7)); FOLD2 = A((2.1, -2.9, 9.6), (1, .3, -.4), (-.4, -.8, .4), (-.3, .3, 1))
LIMP = A((4.3, -.4, 8.6), (.5, .6, -.2), (.9, .25, -.2), (.2, -1, 0)); LIMP2 = A((3.9, .9, 11.2), (.6, .4, -.6), (.6, .5, 1), (0, -1, 0)); FIST = A((3.2, -1.2, 12.0), (1, .1, -.3), (0, -.1, 1), (-1, 0, 0))
CALM, RAISED, ANGRY, WORRY = ((0, 0), (0, 0)), ((.26, -6), (.26, 6)), ((-.12, 14), (-.12, -14)), ((.20, -22), (.20, 22))
PEN = (V((-3.92, -2.0, .16)), 14.5)                                                # nib, lean


def base(**k):
    'he as built. body: (pitch, roll, yaw, place), neck: (pitch, roll, yaw) shared out over three joints, spring: how far the tail is stretched'
    return dict(dict(pitch=0, roll=0, yaw=0, tilt=0, loc=O, breath=1, spring=0, coil=0, neck=(0, 0, 0), jaw=0, cheek=1, look=(0, 0), lid=(0, 0), brow=CALM, visor=(O, 0), snout=1, load=0, L=GIVE, R=UP, tail=0, tongue=0, folded=0, pen=(O, PEN[1]), world=0, fans=None, busy=1, show=[], hide=[]), **k)


def idle(t):                                    # 4 s. He cannot stand still: weight from one side to the other, twice
    h = abs(sin(tau * t / 2)) ** .7; b = blink(t, .55, 1.95, 2.15, 3.6); up = K(t, (2.3, 0), (2.5, 1), (3.2, 1), (3.4, 0))
    look = K(t, (0, 0), (.4, 0), (.55, 24), (1.3, 24), (1.45, -20), (2.2, -20), (2.35, 0), (4, 0))
    return base(roll=S(t, .5, 5), yaw=S(t, .25, 7), loc=V((S(t, .5, .16), 0, 0)), spring=.07 * h - .02, breath=1 + S(t, 1, .012), neck=(S(t, 1, 3, .1), S(t, .5, -7, -.06), S(t, .25, -9)), jaw=2 + 5 * h,
                cheek=1 + S(t, .5, .03), look=(look, 0), lid=(b - 6 * up, b - 6 * up), brow=blend(CALM, RAISED, up), snout=1 + S(t, 1, .015, .2), L=swing(t, GIVE, GIVE2, 1), R=swing(t, UP2, UP3, 1))


SHOT = .50


def fire(t):                                    # 1.1 s, the shirt leaves at 0.50 s: frame 15 of 33
    air = K(t, (0, 0), (.36, 1), (.44, 1.12), (.50, 0)); kick = K(t, (.47, 0), (.53, 1), (.66, -.25), (.80, .10), (1.0, 0)); wide = K(t, (.46, 0), (.52, 1), (.80, .8), (1.05, 0)); squint = K(t, (.05, 0), (.34, 1), (.46, 1), (.51, 0))
    return base(pitch=-7 * air - 6 * kick, spring=-.05 * air + .07 * kick, breath=1 + .07 * air - .08 * max(0, kick), neck=(-6 * air - 16 * kick, 0, 0), jaw=-3 * air + 17 * max(0, kick), cheek=1 + .55 * air - .12 * max(0, kick),
                look=(0, -10 * air), lid=(46 * squint - 14 * wide,) * 2, brow=blend(blend(CALM, ANGRY, squint), RAISED, wide), snout=1 - .08 * air + (-.30 if kick > 0 else -.5) * kick + 0, load=-1.6 * K(t, (.62, 1), (.94, 0)) if t >= SHOT else -.35 * air,
                L=K(t, (0, GIVE), (.32, BELLY), (.46, BELLY), (.58, HIGH2), (.80, HIGH), (1.1, GIVE)), R=K(t, (0, UP), (.32, EARS), (.46, EARS), (.58, HIGH2), (.80, HIGH), (1.1, UP)), hide=['TT_Loaded', 'S4_Loaded'] if SHOT <= t < .66 else [], show=['T2_FX_Spray'] if .10 < t < .40 else [], shot=1)


def goal(t):                                    # 2 s: two jumps, both arms in the air
    j = K(t, (0, 0), (.16, -1), (.34, 1.15), (.52, -.6), (.72, 1.15), (.92, -.6), (1.12, 1), (1.36, -.4), (1.6, .15), (2, 0)); w = K(t, (0, 0), (.25, 1), (1.4, 1), (1.9, 0)); a = swing(t, HIGH, HIGH2, 2.5)
    return base(spring=.10 * j, roll=w * S(t, 1.25, 7), yaw=w * S(t, 1.25, 12, .25), pitch=-4 * w, neck=(-13 * w, w * S(t, 1.25, -8), 0), jaw=19 * w, cheek=1 + .08 * w, lid=(blink(t, .16, 1.55) - 10 * w,) * 2, brow=blend(CALM, RAISED, w), look=(0, 8 * w), snout=1 + .05 * j * w,
                L=K(t, (0, GIVE), (.14, LOW), (.34, a), (1.4, a), (2, GIVE)), R=K(t, (0, UP), (.14, LOW), (.34, a), (1.4, a), (2, UP)), fans=lambda i: .85 * w * abs(sin(tau * (1.25 * t + i * .37))))


def wave(t):                                    # 3 s, goes round once. Home Game: he conducts, the eight blocks get up one after the other
    a = tau * t / 3; r = lambda p: max(0, sin(a + p)) ** 1.5
    return base(yaw=22 * sin(a), roll=6 * cos(a), pitch=-3, spring=.04 * sin(2 * a), neck=(-8, 7 * cos(a), 34 * sin(a)), jaw=12 + 5 * sin(2 * a), look=(16 * sin(a), 4), lid=(blink(t, .7, 2.3) - 5,) * 2, brow=RAISED,
                L=blend(LOW, HIGH, r(pi)), R=blend(LOW, HIGH, r(0)), fans=lambda i: 1.25 * max(0, cos(a - tau * (i - .5) / 8)) ** 3)


def sign(t):                                    # 2.5 s: grabs the golden pen, one swing of the wrist, dots the i, fist in the air
    on = K(t, (.1, 0), (.42, 1), (1.62, 1), (1.95, 0)); w = max(0, min(1, (t - .5) / .85)); q = V((-.55 + 1.1 * w, -.75 + .16 * sin(tau * 3 * w) * (1 - .5 * w), .10 + .10 * abs(cos(tau * 3 * w)))) if .5 <= t <= 1.35 else K(t, (.1, O), (.5, V((-.55, -.75, .2))), (.51, V((-.55, -.75, .2)))) if t < .5 else K(t, (1.35, V((.55, -.75, .2))), (1.46, V((.1, -.55, .9))), (1.56, V((.1, -.55, .08))), (1.66, V((.1, -.55, .6))), (2.0, O))
    lean = PEN[1] - on * (10.5 - 3 * sin(tau * 3 * w) * (0 < w < 1)); d = V((-sin(radians(lean)), 0, cos(radians(lean)))); grip = PEN[0] + q + d * 8.6 + V((.55, .35, 0)); g = (V((-grip.x, grip.y, grip.z)), V((.6, .8, -.6)), V((.5, -1, .1)), V((.8, -.3, 0)))
    f = K(t, (1.6, 0), (1.85, 1), (2.15, 1), (2.5, 0))
    return base(yaw=-9 * on, roll=-6 * on, pitch=7 * on - 5 * f, spring=.08 * f, neck=(10 * on - 10 * f, -6 * on, -16 * on), jaw=16 * f, look=(-14 * on, -16 * on), lid=(18 * on - 10 * f + blink(t, 1.72),) * 2, brow=blend(blend(CALM, ((-.1, 10), (.2, 4)), on), RAISED, f), pen=(q, lean), still=1,
                L=blend(GIVE, g, on), R=K(t, (0, UP), (.45, FOLD2), (1.5, FOLD2), (1.85, FIST), (2.15, FIST), (2.5, UP)), fans=lambda i: .8 * f * abs(sin(tau * (1.6 * t + i * .37))))


LIE = V((-3.55, -.45, -2.15))                   # from his hips as built to his hips on the counter


def out(t):                                     # 3.4 s, stays down
    diz = K(t, (0, 0), (.12, 1), (.62, .7), (.80, 0)); f = K(t, (1.46, 0), (1.95, 1)); fall = ((t - 1.52) / .43) ** 2 if 1.52 < t < 1.95 else float(t >= 1.95); hop = K(t, (1.38, 0), (1.60, 1), (1.95, 0)); bump = K(t, (1.95, 0), (2.05, 1), (2.16, 0), (2.22, .35), (2.29, 0)); down = K(t, (1.3, 0), (1.9, 1)); un = K(t, (1.40, 0), (1.80, 1.08), (1.92, .97), (2.0, 1))
    fold = t if .74 < t < 1.36 else 0; done_ = t >= 1.12; shut = K(t, (0, 0), (.08, 60), (.2, -8), (.6, 20), (1.0, 34), (1.7, 30), (1.95, -10), (2.2, 20), (2.55, 95)); d = V((LIE.x, LIE.y, LIE.z)); hands = swing(t, FOLD, FOLD2, 5)
    q = base(tilt=90 * fall - 5 * bump * (t > 1.95), yaw=-450 * f + 26 * diz * sin(tau * 2.6 * t), roll=diz * S(t, 2.6, 8), pitch=-9 * diz + 6 * (fold > 0), loc=d * f + Z * (.7 * hop + .30 * bump), spring=0, coil=-560 * K(t, (1.3, 0), (1.62, 1), ease=False), neck=(K(t, (0, 0), (.1, -24), (.5, 6), (.85, 24), (1.25, 26), (1.7, 0), (1.95, -12), (2.05, 6), (2.2, -14), (3.4, -14)), diz * S(t, 2.6, -16) + K(t, (2.2, 0), (2.7, 9)), 0),
             jaw=K(t, (0, 0), (.1, 18), (.7, 8), (1.2, 2), (1.7, 16), (2.2, 13), (3.4, 11)), cheek=1 - .1 * diz, look=(diz * S(t, 3.2, 26), diz * S(t, 3.2, 20, .25) - (14 if fold else 0)), lid=(shut, shut), brow=blend(blend(CALM, WORRY, K(t, (0, 0), (.15, 1), (2.2, 1), (2.45, 0))), ((.42, 0), (.42, 0)), K(t, (2.1, 0), (2.35, 1))),
             visor=(V((0, -.62, -.30)) * K(t, (2.12, 0), (2.42, 1.1), (2.52, 1)), 21 * K(t, (2.12, 0), (2.42, 1.12), (2.52, 1))), snout=1 + .12 * diz * sin(tau * 5 * t) - .15 * bump, load=1.0 * K(t, (2.66, 0), (2.76, 1), (2.96, 0)) - .5 * K(t, (2.0, 0), (2.6, 1), (2.66, 1), (2.76, 0)),
             L=K(t, (0, GIVE), (.12, HIGH2), (.4, EARS), (.62, EARS), (.80, hands), (1.24, hands), (1.37, EARS), (1.5, HIGH2), (1.9, LIMP), (2.0, LIMP2), (2.15, LIMP)), R=K(t, (0, UP), (.12, HIGH), (.4, EARS), (.62, EARS), (.80, hands), (1.24, hands), (1.37, EARS), (1.5, HIGH), (1.95, LIMP2), (2.05, LIMP), (2.2, LIMP2)),
             tail=un if t > 1.40 else 0, tongue=K(t, (1.95, 0), (2.1, 1)), folded=K(t, (1.12, .2), (1.24, 1.15), (1.32, 1)) if done_ else 0, world=down, busy=K(t, (0, 1), (1.2, 0)), hide=(['TT_Shirt', 'T3_Shirt'] if done_ else []) + (['TT_Coil', 'S2_Pads'] if t > 1.62 else []))
    return q


def revive(t):                                  # 1.5 s, from the end of KnockedOut: the same way back, without the folding
    u = K(t, (0, 3.4), (.30, 2.16), (.36, 1.95), (.82, 1.36), ease=False) if t < .82 else K(t, (.82, 1.36), (.84, .70), (1.15, 0)); q = out(max(0, u)); j = K(t, (.80, 0), (.95, -1), (1.12, 1), (1.28, -.35), (1.5, 0)); q['spring'] = .09 * j; q['world'] = K(t, (.3, 1), (.9, 0))
    if t >= .82: q['hide'] = []; q['folded'] = 0; w = K(t, (.82, 1), (1.05, 1), (1.5, 0)); q['jaw'] += 14 * w; q['brow'] = blend(CALM, RAISED, w)
    if t > .70: q['L'] = K(t, (1.2, HIGH2), (1.5, GIVE)); q['R'] = K(t, (1.2, HIGH), (1.5, UP))
    q['busy'] = K(t, (.6, 0), (1.5, 1)); return q


CLIPS = {  # name: (function, seconds, loops, frames a second in moves.json, what happens)
    'Idle': (idle, 4., 1, 15, 'Shifts from one side to the other, wags the foam finger, looks around, blinks'),
    'Fire': (fire, 1.1, 0, 30, 'Cheeks swell, belly squeezes, thoomp. The shirt leaves the snout at 0.50 s, frame 15'),
    'Goal': (goal, 2., 0, 15, 'Three hops with both arms in the air. At tier 6 the crowd hops too'),
    'Wave': (wave, 3., 1, 15, 'Home Game: he conducts, the eight blocks get up one after the other, once round in 3 s'),
    'Sign': (sign, 2.5, 0, 30, 'Star signing 6: signs with the golden pen from 0.50 s to 1.35 s, dot on the i at 1.56 s, fist in the air at 1.85 s'),
    'KnockedOut': (out, 3.4, 0, 30, 'Dizzy, folds his shirt (0.75 to 1.25 s), the tail unrolls, he hits the counter at 1.95 s, the visor slides over his eyes. Stays down'),
    'Revive': (revive, 1.5, 0, 30, 'Starts where KnockedOut ends. Up at 0.82 s, arms in the air')}


def ambient(P, W, t, T, k):
    'things that never stop by themselves. k: 1 = running, 0 = stopped'
    o = {}; turns = lambda f: round(f * T) / T if T else f; B = lambda n: P[n].matrix_basis; R = lambda a, ax: Matrix.Rotation(radians(a), 4, ax); s = lambda f, a, p=0.: a * k * sin(tau * (turns(f) * t + p))
    for n, p in (('TT_Flag_L', 0), ('TT_Flag_R', .3)): o[n] = B(n) @ R(s(.75, 11, p), 'Z')
    o['TT_Fin'] = B('TT_Fin') @ R(s(2, 13), 'Z'); o['T3_Drum'] = B('T3_Drum') @ R(360 * turns(1) * t * (k > 0) % 360, 'Y')
    o['S1_Shirt'] = B('S1_Shirt') @ R(s(.5, 7, .2), 'Y') @ R(s(.75, 5), 'X'); o['S3_Subs'] = Matrix.Translation(Z * k * .16 * abs(sin(pi * turns(2) * t))) @ B('S3_Subs')
    for n, p in (('T4_Crabs_A', 0), ('T4_Crabs_B', .5)): o[n] = Matrix.Translation(Z * k * .42 * abs(sin(pi * (turns(2) * t + p)))) @ B(n)
    o['S6_Rotor'] = B('S6_Rotor') @ R(-360 * turns(2) * t % 360, 'Z'); o['S6_TailRotor'] = B('S6_TailRotor') @ R(360 * turns(2) * t % 360, 'X'); o['S4_FX_Fuse'] = B('S4_FX_Fuse') @ R(360 * turns(.5) * t % 360, 'Y') @ Matrix.Scale(1 + .22 * sin(tau * turns(4) * t), 4)
    for i in range(1, 5): o[f'S6_Cam_{i}'] = B(f'S6_Cam_{i}') @ R(s(.5, 7, i * .3), 'Z') @ R(s(.25, 5, i * .2), 'X')
    o['S6_Sail'] = B('S6_Sail') @ R(s(.5, 3), 'X'); o['T4_Pom_L'] = B('T4_Pom_L') @ R(s(4, 14), 'Y'); o['T4_Pom_R'] = B('T4_Pom_R') @ R(s(4, 14, .5), 'Y'); return o


def pose(g, clip, t):
    f, T, loop, _, _ = CLIPS[clip]; t = t % T if loop else min(t, T); q = f(t); P, W = g['P'], g['WM']; R = lambda a, ax: Matrix.Rotation(radians(a), 4, ax); M = Matrix.Translation; B = lambda n: P[n].matrix_basis
    out_ = ambient(P, W, t, T, q['busy']); BP, CC, CT = g['BP_'], g['CC'], g['CT']
    out_['TT_Coil'] = M(CC + Z * (CC.z - CT) * q['spring'] + V((q['loc'].x * (.4 if not q['tail'] else 1), 0, 0))) @ R(q['coil'], 'X') @ Matrix.Diagonal((1, 1, 1 + q['spring'], 1))
    if q['tail']: k = max(.04, 1 - q['tail'] * 1.6); out_['TT_Coil'] = M(CC + V((q['loc'].x, 0, 0))) @ R(q['coil'], 'X') @ Matrix.Scale(k, 4)
    body = M(BP + q['loc'] + Z * (BP.z - CT) * q['spring']) @ R(q['tilt'], 'Y') @ R(q['yaw'], 'Z') @ R(q['pitch'], 'X') @ R(q['roll'], 'Y'); k = q['breath']; out_['TT_Body'] = body @ Matrix.Scale(k, 4)
    n = q['neck']; same = Matrix.Scale(1 / k, 4)
    for nm, w in (('TT_Neck1', .30), ('TT_Neck2', .30), ('TT_Head', .40)): out_[nm] = B(nm) @ (same if nm == 'TT_Neck1' else Matrix()) @ R(n[2] * w, 'Z') @ R(n[1] * w, 'Y') @ R(n[0] * w, 'X')
    out_['TT_Jaw'] = B('TT_Jaw') @ R(q['jaw'], 'X'); v, a = q['visor']; out_['TT_Visor'] = M(v) @ B('TT_Visor') @ R(a, 'X')
    for nm in ('TT_Snout', 'S4_Cannon'): z = q['snout'] if nm == 'TT_Snout' else 1; out_[nm] = B(nm) @ M(V((0, 0 if nm == 'TT_Snout' else 1.6 * (1 - q['snout']), 0))) @ Matrix.Diagonal((1 + (1 - z) * .45, z, 1 + (1 - z) * .45, 1))
    for nm in ('TT_Loaded', 'S4_Loaded'): out_[nm] = B(nm) @ M(V((0, -q['load'], 0)))
    for s, nm, h in ((-1, 'L', q['L']), (1, 'R', q['R'])):
        m = lambda v: V((v.x * s, v.y, v.z)); w = m(h[0])
        if q.get('still') and s < 0: w = W['TT_Body'] @ (out_['TT_Body'].inverted() @ w)          # the hand holds something that stands on the ground
        u, fo, ha = g['arm'](s, w, m(h[1]), m(h[2]), m(h[3])); out_['TT_Upper_' + nm] = W['TT_Body'].inverted() @ u @ same; out_['TT_Fore_' + nm] = u.inverted() @ fo; out_['TT_Hand_' + nm] = fo.inverted() @ ha
        j = 0 if s < 0 else 1; out_['TT_Cheek_' + nm] = B('TT_Cheek_' + nm) @ Matrix.Scale(q['cheek'], 4); E = B('TT_Eye_' + nm); out_['TT_Eye_' + nm] = M(E.translation) @ R(q['look'][0], 'Z') @ R(-q['look'][1], 'X') @ E.to_quaternion().to_matrix().to_4x4()
        out_['TT_Lid_' + nm] = B('TT_Lid_' + nm) @ R(q['lid'][j], 'X'); dz, a = q['brow'][j]; out_['TT_Brow_' + nm] = M(Z * dz) @ B('TT_Brow_' + nm) @ R(a, 'Y')
    pq, lean = q['pen']; out_['S6_Pen'] = M(PEN[0] + pq) @ R(-lean, 'Y')
    for i in range(1, 9): out_[f'T6_Fans_{i}'] = M(Z * (q['fans'](i) if q['fans'] else .10 * q['busy'] * abs(sin(pi * (round(1.5 * T) / T * t + i * .37))))) @ B(f'T6_Fans_{i}')
    if q['world'] or clip in ('KnockedOut', 'Revive'):          # what hung on his back stays standing while he goes down
        k = q['world']; inv = out_['TT_Body'].inverted()
        for nm, d, a in (('S1_Pole', V((0, .25, -6.6)), 0), ('S3_Board', V((0, -.35, -8.7)), 0), ('S6_Seat', V((0, .9, 3.1)), -7)):
            free = min(1, k * 1.6); up_ = W['TT_Body'].inverted() @ W[nm]; w = M(d * k) @ W[nm] @ R(a * k, 'X'); w0 = out_['TT_Body'] @ up_; out_[nm] = inv @ (M(w0.translation.lerp(w.translation, free)) @ w0.to_quaternion().slerp(w.to_quaternion(), free).to_matrix().to_4x4()) if k else up_
        hop = 1.5 * sin(pi * k); out_['T2_Can'] = M(V((-3.6, 3.3, -2.3)) * k + Z * hop) @ B('T2_Can'); out_['T2_Board'] = M(V((3.4, 2.9, -2.3)) * k + Z * hop) @ B('T2_Board'); out_['TT_Piles'] = B('TT_Piles') @ Matrix.Diagonal((1, 1, 1 - .72 * k, 1))
        for nm in ('T4_Crabs_A', 'T4_Crabs_B'): out_[nm] = M(V((0, -2.65 if nm[-1] == 'A' else -2.45, -2.33)) * k + Z * hop) @ out_[nm]
        out_['TT_Fin'] = B('TT_Fin') @ R(84 * min(1, k * 1.4), 'Z')
    show, hide = list(q['show']), list(q['hide'])
    if q['tail']: show.append('TT_Tail_Flat'); k = max(.05, q['tail']); H_ = out_['TT_Body'] @ V((0, 0, 0)); F0 = W['TT_Tail_Flat'].translation; out_['TT_Tail_Flat'] = M(F0 + (H_ - (BP + LIE)) * (1 if q['tilt'] < 90 else 0)) @ Matrix.Diagonal((k, min(1, .4 + .6 * k), min(1, .4 + .6 * k), 1))
    if q['tongue']: show.append('TT_Tongue'); out_['TT_Tongue'] = B('TT_Tongue') @ Matrix.Scale(max(.05, q['tongue']), 4)
    if q['folded']: show.append('TT_Folded'); out_['TT_Folded'] = B('TT_Folded') @ Matrix.Scale(max(.05, q['folded']), 4)
    return out_, show, hide


def write(g, path):
    'moves.json for the game: place, turn (x y z w) and size of each moving part, in Blender axes and metres, relative to its parent'
    d = dict(axes='Blender: Z up, front -Y, metres. rot is x y z w. Everything is relative to the parent part', shirt_leaves=dict(clip='Fire', seconds=SHOT, frame=round(SHOT * 30)), clips={})
    for c, (f, T, loop, fps, note) in CLIPS.items():
        n = round(T * fps); fr = [pose(g, c, i / fps if not loop or i < n else 0) for i in range(n + 1)]; parts = {}
        for k in {k: 0 for f_ in fr for k in f_[0]}:
            L = [f_[0].get(k, g['P'][k].matrix_basis).decompose() for f_ in fr]; qs = []
            for _, q, _ in L: q = -q if qs and q.dot(qs[-1]) < 0 else q; qs.append(q)
            e = dict(loc=[[round(v, 3) for v in l] for l, _, _ in L], rot=[[round(v, 4) for v in (q.x, q.y, q.z, q.w)] for q in qs]); z = [[round(v, 3) for v in s] for _, _, s in L]
            if any(abs(v - 1) > .002 for s in z for v in s): e['scale'] = z
            for x in e:
                if all(v == e[x][0] for v in e[x]): e[x] = e[x][:1]
            if all(len(v) == 1 for v in e.values()) and (Matrix.LocRotScale(L[0][0], qs[0], L[0][2]) - g['P'][k].matrix_basis).median_scale < 1e-4 and max(abs(a - b) for r, s in zip(Matrix.LocRotScale(L[0][0], qs[0], L[0][2]), g['P'][k].matrix_basis) for a, b in zip(r, s)) < 1e-3: continue          # does not move here
            parts[k] = e
        sw = lambda i, m: [[round(j / fps, 2), int(m in fr[j][i])] for j in range(n + 1) if j == 0 or (m in fr[j][i]) != (m in fr[j - 1][i])]
        d['clips'][c] = dict(seconds=T, loop=bool(loop), fps=fps, about=note, parts=parts, show={m: sw(1, m) for m in sorted({x for f_ in fr for x in f_[1]})}, hide={m: sw(2, m) for m in sorted({x for f_ in fr for x in f_[2]})})
    json.dump(d, open(path, 'w'), separators=(',', ':')); return d
