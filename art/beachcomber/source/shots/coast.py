# He searches, and next to him the ones that are already in the game: two surfers, the rubber surfer and the leader
# PLACE 1 230
K = cast('surfer-crowd', ['surfer-%s_LOD0' % k for k in LOOKS], 'Run', (1, 5, 10, 14), CROWD); ME = ['surfer-beachcomber_LOD0', 'spoon_neck_LOD0', 'lamp_on_LOD0'] + ['sack_%d_LOD0' % k for k in (2, 4)]; R1 = cast('beachcomber', ME, 'Comb_Run', 10); F1 = cast('beachcomber', ME, 'Comb_Flee', 17)
RU = cast('rubber', ['surfer-rubber_LOD0'], 'Rubber_Run', 6, OTHERS); LE = cast('leader', ['surfer-leader_LOD0'], 'Leader_March', 5, OTHERS); p, d, n = road(PL[0], PL[1]); cam = on(p + d * 13, 1.75)
def at(t, s): return p + d * 13 - d * t + n * s
def stand(ms, t, s, turn=0, k=1.0): q = at(t, s); put(ms, Matrix.Translation(on(q)) @ tilt(q.x, q.y) @ T(r=(0, 0, yaw(d) + turn), s=k))
stand([R1[0][q] for q in ('surfer-beachcomber_LOD0', 'spoon_neck_LOD0', 'lamp_on_LOD0', 'sack_2_LOD0')], 5.9, -.35, 24, 1.1)
stand([F1[0][q] for q in ('surfer-beachcomber_LOD0', 'spoon_neck_LOD0', 'sack_4_LOD0')], 9.2, 2.9, -42, 1.1)
stand([K[1][0]['surfer-kip_LOD0']], 7.6, -2.45, 8); stand([K[2][0]['surfer-luna_LOD0']], 12.4, 1.15, -6); stand([RU[0]['surfer-rubber_LOD0']], 11.6, -4.6, 10, 1.1); stand([LE[0]['surfer-leader_LOD0']], 12.0, -1.7)
for t, s, k, f in ((13, -4.4, 'coco', 0), (14.5, 1.6, 'finn', 3), (16, -2.4, 'bo', 2), (17, 4.6, 'june', 1), (19, .6, 'kip', 0), (20, -4.2, 'luna', 3), (22, 2.8, 'coco', 1), (24, -1.4, 'june', 2), (26, 5, 'bo', 0), (27, 1.2, 'finn', 1), (30, -3.8, 'kip', 2)): stand([K[f][0]['surfer-%s_LOD0' % k]], t, s, U(-12, 12))
camera(cam, on(at(9, .1), 1.12), 32); render()
