# Is he easy to spot? 80 surfers from where the game's camera sits, with him at 14, 23, 32, 41, 50 and 60 m, 10% bigger like all new enemies. Everybody in the version the game shows at that distance
# PLACE 1 230
FR = (1, 5, 10, 14); LV = (1, 2, 3); lod = lambda t: 1 if t < 30 else 2 if t < 60 else 3
KD = cast('surfer-crowd', ['surfer-%s_LOD%d' % (k, l) for k in LOOKS for l in LV], 'Run', FR, CROWD); ME = ['surfer-beachcomber_LOD%d' % l for l in LV] + ['sack_%d_LOD%d' % (k, l) for k in (1, 2, 3, 4) for l in LV] + ['lamp_on_LOD%d' % l for l in LV]
BR = cast('beachcomber', ME, 'Comb_Run', (4, 10, 22, 30)); BF = cast('beachcomber', ME, 'Comb_Flee', (17, 40)); p, d, n = road(PL[0], PL[1]); cam = on(p + d * 13, 4.6); P_ = []
def at(t, s): return p + d * 7 - d * t + n * s
for i, (t, s, size, away) in enumerate(((14, -2.4, 2, 0), (23, 3.0, 4, 0), (32, -3.0, 3, 0), (41, 1.4, 4, 1), (50, 4.2, 3, 0), (50, -3.6, 4, 0), (60, .2, 4, 0))):
    q = at(t, s); P_.append((q, 2.0)); fl = size == 4; e = (BF[i % 2] if fl else BR[i % 4])[0]; put([e['surfer-beachcomber_LOD%d' % lod(t)], e['sack_%d_LOD%d' % (size, lod(t))], e['lamp_on_LOD%d' % lod(t)]], Matrix.Translation(on(q)) @ tilt(q.x, q.y) @ T(r=(0, 0, yaw(d) + 180 * away + U(-10, 10)), s=1.1))
N = 0
for i in range(9000):
    if N >= 74: break
    t = 10 + 54 * U(0, 1); s = U(-1, 1) * (3.2 + t * .07); q = at(t, s)
    if any((q - z).xy.length < (1.0 + k) * .5 for z, k in P_): continue
    P_.append((q, 1.0)); N += 1; put([KD[ran.randrange(4)][0]['surfer-%s_LOD%d' % (ran.choice(LOOKS), lod(t))]], Matrix.Translation(on(q)) @ T(r=(0, 0, yaw(d) + U(-14, 14))))
print('RESULT crowd', N + 7); camera(cam, on(p - d * 15, 1.9), 34); render()
