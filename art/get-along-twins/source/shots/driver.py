# From where the game's camera sits: about 80 surfers, the twins at 14, 27, 38 and exactly 50 metres. Everybody in the version for that distance, special ones 10 per cent bigger
# PLACE 1 230
CR = ART + '/surfers/crowd'; LV = (1, 2, 3); FR = (1, 5, 10, 14); lod = lambda t: 1 if t < 30 else 2 if t < 60 else 3; p, d, n = road(PL[0], PL[1]); face_ = yaw(d); cam = on(p + d * 13, 4.6); P_ = []
def at(t, s): return p + d * 7 - d * t + n * s
KD = cast('surfer-crowd', ['surfer-%s_LOD%d' % (k, l) for k in LOOKS for l in LV], 'Run', FR, CR); GEAR = cast('tough-coast', ['tough1_LOD%d' % l for l in LV] + ['tough2-%s_LOD%d' % (k, l) for k in LOOKS for l in LV], 'Run', FR, OLD); RU = cast('rubber', ['surfer-rubber_LOD%d' % l for l in LV], 'Rubber_Run', 6, OLD)[0]
# distance from the camera is t + 6
for t, s, f in ((9, .3, 9), (21, -3.6, 4), (32, 3.4, 15), (44, -1.2, 1)):
    q = at(t, s); P_.append((q, 2.9 if t < 30 else 2.6)); stand(pair('Twin_Run', f, lod(t + 6)), q, face_ + U(-6, 6))
for w, t, s in (('r', 13, -3.2), ('1', 14, 4.0), ('2', 24, 2.6), ('r', 44, 4.6), ('2', 44, -5.6), ('1', 38, -4.2)):
    q = at(t, s); P_.append((q, 1.7)); l = lod(t + 6); k = ran.choice(LOOKS); fr = ran.randrange(4); stand([RU['surfer-rubber_LOD%d' % l]] if w == 'r' else [KD[fr][0]['surfer-%s_LOD%d' % (k, l)], GEAR[fr][0]['tough1_LOD%d' % l if w == '1' else 'tough2-%s_LOD%d' % (k, l)]], q, face_ + U(-8, 8))
N = 0
for i in range(9000):
    if N >= 66: break
    t = 9 + 50 * U(0, 1); s = U(-1, 1) * (3.4 + t * .07); q = at(t, s)
    if any((q - z).xy.length < (1.0 + k) * .5 for z, k in P_): continue
    if t < 9 + 0 or any(0 < tt - t < 4 and abs(ss - s) < 1.6 for tt, ss in ((9, .3), (21, -3.6))): continue      # nobody straight in front of the near ones
    P_.append((q, 1.0)); N += 1; stand([KD[ran.randrange(4)][0]['surfer-%s_LOD%d' % (ran.choice(LOOKS), lod(t + 6))]], q, face_ + U(-14, 14), 1)
print('RESULT crowd', N + 14)
if os.getenv("FAR"): NAME = "far"
camera(cam, on(p - d * 15, 1.9) if not os.getenv('FAR') else on(at(44, -1.2), 1.4), 34 if not os.getenv('FAR') else 150); render()
