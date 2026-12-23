# One beam, six colours, and nobody can look away. Same stretch of road as the picture of the laser headlights
# PLACE 2 262
W = weapon('hall-of-mirrors'); LOOKS_ = [('Surfer_Admire', f) for f in (1, 13, 25, 37)]; DAZE = [('Surfer_Dazzled', f) for f in (10, 16, 22)]
HANDS = {}


def mirrors_too(clips):
    """The crowd's six looks do not carry the hand mirror, so it is taken from surfer-mirror.blend in the same poses."""
    c, o = bring(EVO + '/hall-of-mirrors/surfer-mirror.blend'); arm = next(x for x in o if x.type == 'ARMATURE'); m = next(x for x in o if x.name.startswith('Extra_PocketMirror'))
    for n, f in clips:
        for t in arm.animation_data.nla_tracks: t.mute = t.name != n
        arm.update_tag(); S.frame_set(0); S.frame_set(f); HANDS[n, f] = one(m, I4)
    drop(c)


surfers(LOOKS_ + DAZE, big=(1, 15)); breakers([('Breaker_Pose', 1)]); mirrors_too(LOOKS_)
p, d, n = road(PL[0], PL[1]); bp = on(p + d * 5.0 + n * 1.2); h = yaw(-d); cam = on(p + d * 13.2 - n * .6, 5.9)
SEAT = {'L': T((.493, -1.709, .953), s=.8), 'R': T((-.493, -1.709, .953), s=.8)}
BM = buggy(bp, h - 4, 0, 0, [(fresh(W['MirrorAnt_L'], 'MirrorAnt_L_Aim', 5), SEAT['L']), (fresh(W['MirrorAnt_R'], 'MirrorAnt_R_Aim', 5), SEAT['R'])])
for x in W.values(): x.hide_render = False
beams = {i: fresh(W['RainbowBeam_%d' % i], 'Beam_Run', 5) for i in range(1, 7)}; flash = {f: fresh(W['BounceFlash'], 'Flash_Pop', f) for f in (4, 5, 6)}      # a third of a metre is enough, or it hides the surfer


def shaft(i, a, b, wide=1.0):
    v = b - a; put(beams[(i - 1) % 6 + 1], Matrix.Translation(a) @ v.to_track_quat('-Y', 'Z').to_matrix().to_4x4() @ T(s=(wide * .55, v.length / 8, wide * .55)))


def zigzag(start, stops, first):
    """From the ant's mirror to the first surfer, and on from mirror to mirror. stops: (forward, sideways, clip or breaker)."""
    at = start
    for k, (f, s_, who) in enumerate(stops):
        q = on(p - d * f + n * s_); seen.append(q); big = who == 'breaker'; turn = yaw(cam - q) + (12 if big else (24, -20, 16)[k % 3]); M = Matrix.Translation(q) @ T(r=(0, 0, turn))
        if big: put(ACTS['Breaker_Pose', 1], M); hand = q + Z * 1.9 + (cam - q).normalized() * .7
        else: put(ACTS[who], M); put([HANDS[who]], M); P = [M @ v.co for v in HANDS[who].vertices]; hand = sum(P, V((0, 0, 0))) / len(P)
        shaft(first + k, at, hand); put(flash[4 + k % 3], Matrix.Translation(hand + (cam - hand).normalized() * .35) @ T(r=(0, 0, yaw(cam - hand)), s=.34)); at = hand


seen = []; lamp = lambda s: BM @ SEAT[s] @ V((0, -.30, 1.30))
zigzag(lamp('L'), [(1.6, -3.4, LOOKS_[0]), (3.4, 2.6, LOOKS_[1]), (6.2, -2.6, LOOKS_[2]), (8.6, 3.4, 'breaker')], 1)
zigzag(lamp('R'), [(-1.4, 4.4, LOOKS_[3]), (-5.0, 4.6, LOOKS_[1])], 4)
for k, (f, s_) in enumerate(((.4, .2), (4.6, -5.0), (5.2, 5.6))): q = on(p - d * f + n * s_); seen.append(q); put(ACTS[DAZE[k]], Matrix.Translation(q) @ T(r=(0, 0, yaw(cam - q) + 30 - 30 * k)))
crowd(p - d * 11, -d, 54, 6.8, 18, keep=lambda q: all((q - z).xy.length > 1.4 for z in seen), look=tuple(bp), bigs=.05); camera(cam, on(p - d * 1.2, 1.5), 25); render()
