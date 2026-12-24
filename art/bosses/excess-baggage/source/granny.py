"""The old lady who comes to fetch him: her skeleton, her clips and the leash. Granny_Fetch runs next to Wipeout, frame by frame, from the same spot."""
from base import *
from moves import limb, aim, lerp, EASE, CLIPS as HIS
import moves, props
G = props.bone_list(); SMALL = 'g_leash1', 'g_leash2', 'g_leash3'
for n, y in zip(SMALL, (-.3, -.6, -.9)): G[n] = (V((0, y, .9)), V((0, y, 1.1)), 'g_root')
G.pop('g_leash')
STEP = .26      # half a step, so four of these are one full stride


def track(keys, f):
    for a, b in zip(keys, keys[1:]):
        if f <= b[0]: return lerp(a[1], b[1], EASE[b[2] if len(b) > 2 else 's'](max(0, (f - a[0]) / (b[0] - a[0]))))
    return keys[-1][1]


def pose(at=(0, 0, 0), yaw=0, phase=0, amp=0, lean=0, turn=0, nod=0, tilt=0, hands=(None, None), bob=0, leash=None):
    """hands: where the left and right hand go, seen from her. leash: where the other end is in the world, None keeps it in her pocket."""
    g = Matrix.Translation(V(at)) @ rot(0, 0, yaw).to_4x4(); w = {'g_root': g}; u = [(phase + s) % 1 for s in (0, .5)]; lift = abs(sin(tau * phase)) * .03 * amp; hips = g @ about(V((0, .02, .62)), rot(lean * .35, 2.5 * amp * sin(tau * phase), 5 * amp * cos(tau * phase)), (0, 0, lift + bob - .02 * amp)); w['g_hips'] = hips
    ch = hips @ about(V((0, .02, .85)), rot(lean * .65, 0, -8 * amp * cos(tau * phase) + turn * .4)); w['g_chest'] = ch; w['g_head'] = ch @ about(V((0, -.04, 1.22)), rot(nod - lean * .6, tilt, turn * .6)); R = ch.to_3x3()
    for i, (t, s) in enumerate((('_L', 1), ('_R', -1))):
        a0, e0, h0 = G['g_arm1' + t][0], G['g_arm2' + t][0], G['g_arm2' + t][1]; sw = .16 * amp * sin(tau * phase + (0 if s > 0 else pi)); goal = ch @ (h0 + V((0, sw - .02, .03 * abs(sw)))) if hands[i] is None else g @ V(hands[i]); a = ch @ a0; k, h = limb(a, (e0 - a0).length, (h0 - e0).length, goal, R @ V((s * .8, .8, -.2))); hint, hw = V((0, -1, .2)), R @ V((0, -1, .2)); w['g_arm1' + t] = aim(a0, e0 - a0, a, k - a, hint, hw); w['g_arm2' + t] = aim(e0, h0 - e0, k, h - k, hint, hw)
        if s > 0: hand = h
        l0, k0, f0 = G['g_leg1' + t][0], G['g_leg2' + t][0], G['g_leg2' + t][1]; q = u[i]; y, z = (-STEP + 4 * STEP * q, 0) if q < .5 else (STEP - 4 * STEP * (q - .5), .13 * sin(tau * (q - .5))); foot = g @ (f0 + V((0, y * amp, z * amp))); a = hips @ l0; k, f = limb(a, (k0 - l0).length, (f0 - k0).length, foot, g.to_3x3() @ -Y); hint, hw = X, g.to_3x3() @ X; w['g_leg1' + t] = aim(l0, k0 - l0, a, k - a, hint, hw); w['g_leg2' + t] = aim(k0, f0 - k0, k, f - k, hint, hw)
    if leash is None: ends = [(hand, .001)] * 3
    else: e = V(leash); ends = [(hand, 1), ((hand + e) / 2 - Z * max(.04, .7 - .35 * (e - hand).length), 1), (e, 1)]
    for n, (p, k) in zip(SMALL, ends): w[n] = Matrix.Translation(p) @ Matrix.Scale(k, 4) @ Matrix.Translation(-G[n][0])
    return w


def ring(f):
    """The string of his BITES tag during Wipeout: that's where she clips it on."""
    return HIS['Wipeout'][3](f - 1)['small_body'] @ V((-.78, -.9, 1.3))


AT = [(1, V((7.4, -.7, 0))), (56, V((7.4, -.7, 0))), (102, V((2.7, -.7, 0)), 'l'), (107, V((2.45, -.75, 0)), 'out'), (113, V((2.45, -.75, 0))), (120, V((1.6, -1.05, 0))), (126, V((1.6, -1.05, 0))), (134, V((2.35, -1.1, 0)), 'in'), (171, V((5.25, -1.1, 0)), 'l')]
YAW = [(1, -90), (100, -90), (106, -72), (112, -76), (119, -108), (125, -108), (133, 90), (171, 90)]
_walked = [0.]
for f_ in range(2, 173): _walked.append(_walked[-1] + (track(AT, f_) - track(AT, f_ - 1)).length)
def fetch(i):
    f = i + 1; sp = (_walked[min(i + 1, 170)] - _walked[max(i - 1, 0)]) / 2; amp = min(1, sp / .06); joy = track([(100, 0), (105, 1, 'o'), (112, 1), (116, 0)], f) if f > 100 else 0; clip = track([(115, 0), (121, 1), (125, 1), (131, 0)], f) if f > 115 else 0; at = track(AT, f); yaw = track(YAW, f); up = ring(f); hop = .05 * abs(sin((f - 100) * .55)) * joy
    free = (None, None)
    if joy > 0: free = [(V((s * .33, -.12, .69))).lerp(V((s * .42, -.3, 1.45 + .05 * sin(f * 1.3 + s))), joy) for s in (1, -1)]
    if clip > 0 or f >= 125: inv = (Matrix.Translation(at) @ rot(0, 0, yaw).to_4x4()).inverted(); rest = V((.33, -.12, .69)); hold = V((.36, .1, .95 + .02 * sin(f * .9))); free = [(hold if f >= 125 else rest).lerp(inv @ up, clip), None]
    return pose(at, yaw, _walked[i] / (4 * STEP), amp, lean=5 + 8 * clip - 6 * joy, turn=track([(1, 0), (138, 0), (144, -38), (156, -38), (162, 0), (171, 0)], f) if f > 126 else 0, nod=-10 * joy - 12 * clip, tilt=8 * sin(f * .35) * joy, hands=free, bob=hop, leash=None if f < 122 else up)


def wave(i):
    t = tau * i / 60; return pose(lean=3, nod=3 * sin(2 * t), tilt=6 * sin(t), turn=8 * sin(t), hands=((.4 + .09 * sin(4 * t), -.22, 1.5), None), bob=-.012 * (1 - cos(2 * t)) / 2)


def walk(i): return pose(phase=i / 14, amp=1, lean=5, tilt=2 * sin(tau * i / 14))
CLIPS = {'Granny_Fetch': (170, False, fetch), 'Granny_Walk': (14, True, walk), 'Granny_Wave': (60, True, wave)}


def leash(P):
    """Three bones pull it into any curve: one end, the belly and the other end."""
    o = props.leash(P); c = coords(o); t = np.clip((-.3 - c[:, 1]) / .6, 0, 1); put(o, {SMALL[0]: (1 - t) ** 2, SMALL[1]: 2 * t * (1 - t), SMALL[2]: t ** 2}); return o


def build(arm):
    for n, (k, loop, fn) in CLIPS.items(): world_clip(arm, G, n, k, loop, fn, SMALL)
