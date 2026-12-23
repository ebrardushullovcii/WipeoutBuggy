# The twins on the beach road next to finished surfers: the rubber surfer and three of the crowd. Everybody runs
# PLACE 1 230
CR = ART + '/surfers/crowd'; p, d, n = road(PL[0], PL[1]); face_ = yaw(d)
def at(t, s): return p + d * 7 - d * t + n * s
KD = cast('surfer-crowd', ['surfer-%s_LOD0' % k for k in LOOKS], 'Run', (3, 7, 12, 16), CR); RU = cast('rubber', ['surfer-rubber_LOD0'], 'Rubber_Run', 8, OLD)[0]['surfer-rubber_LOD0']
stand(pair('Twin_Run', 9), at(8.6, .15), face_ + 6)
stand([RU], at(9.6, -2.75), face_ - 10)
for k, t, s, f, a in (('luna', 9.7, 2.9, 1, 12), ('kip', 12.0, 1.7, 0, 4), ('coco', 12.6, -1.4, 2, -8), ('june', 14.6, 3.6, 3, 9), ('bo', 14.9, .3, 1, 0), ('finn', 15.5, -3.4, 0, -4), ('coco', 18.0, 1.9, 3, 5), ('kip', 18.4, -1.6, 2, -5), ('luna', 20.5, -3.8, 0, 3), ('june', 21.5, .4, 2, 3), ('bo', 21.8, 3.9, 0, 3)): stand([KD[f][0]['surfer-%s_LOD0' % k]], at(t, s), face_ + a, 1)
camera(on(at(1.2, .5), 1.95), on(at(9.6, .05), 1.38), 38); render()
