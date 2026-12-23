# Can you see him? 80 surfers from where the game's camera sits. He comes at 14, 26 and 38 m and one at exactly 50 m from the car, with a rubber surfer at 22 and 50 m to compare. Everybody in the version the game shows at that distance
# FAR=1 in the environment shows the far half of the same crowd, three times as big
# PLACE 1 230
FR = (1, 5, 10, 14); LV = (1, 2, 3); lod = lambda t: 1 if t < 30 else 2 if t < 60 else 3
KD = cast('surfer-crowd', ['surfer-%s_LOD%d' % (k, l) for k in LOOKS for l in LV], 'Run', FR, ART + '/surfers/crowd'); RU = cast('rubber', ['surfer-rubber_LOD%d' % l for l in LV], 'Rubber_Run', (1, 6), ART + '/new-enemies'); TR = ours('Tire_Roll', (1, 9, 20, 30), LV)
p, d, n = road(PL[0], PL[1]); cam = on(p + d * 13, 4.6); P_ = []
def at(t, s): return p + d * 7 - d * t + n * s
for w, t, s, f in (('t', 14, 1.7, 0), ('r', 22, -2.6, 0), ('t', 26, -4.6, 1), ('t', 38, 4.6, 3), ('t', 50, -2.6, 2), ('r', 50, 4.0, 1)):
    q = at(t, s); P_.append((q, 3.0 if w == 't' else 1.9)); a = yaw(d); M = Matrix.Translation(on(q)) @ T(r=(0, 0, a), s=1 if w == 't' else 1.1)
    put([TR[f][0]['surfer-tire_LOD%d' % lod(t)] if w == 't' else RU[f][0]['surfer-rubber_LOD%d' % lod(t)]], M)
N = 0
for i in range(9000):
    if N >= 74: break
    t = 10 + 54 * U(0, 1); s = U(-1, 1) * (3.2 + t * .07); q = at(t, s)
    if any((q - z).xy.length < (1.0 + k) * .5 for z, k in P_): continue
    P_.append((q, 1.0)); N += 1; put([KD[ran.randrange(4)][0]['surfer-%s_LOD%d' % (ran.choice(LOOKS), lod(t))]], Matrix.Translation(on(q)) @ T(r=(0, 0, yaw(d) + U(-14, 14))))
print('RESULT crowd', N + 6); FAR = os.getenv('FAR'); camera(cam, on(p - d * (38 if FAR else 15), 1.9), 100 if FAR else 34); render('-far' if FAR else '')
