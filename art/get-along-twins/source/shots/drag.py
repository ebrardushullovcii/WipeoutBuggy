# The tall one is beaten. The short one drags him along, 60 per cent as fast, while the others run past. Behind them a pair that is just waking up
# PLACE 1 230
CR = ART + '/surfers/crowd'; p, d, n = road(PL[0], PL[1]); face_ = yaw(d)
def at(t, s): return p + d * 7 - d * t + n * s
KD = cast('surfer-crowd', ['surfer-%s_LOD0' % k for k in LOOKS], 'Run', (3, 7, 12, 16), CR); RU = cast('rubber', ['surfer-rubber_LOD0'], 'Rubber_Run', 14, OLD)[0]['surfer-rubber_LOD0']
stand(pair('Twin_DragLeft', 21), at(8.8, -.75), face_ + 14)
stand(pair('Twin_WakeRight', 38), at(11.6, 2.45), face_ + 4)
stand([RU], at(14.8, -2.7), face_ - 6)
for k, t, s, f, a in (('kip', 13.4, -.5, 0, 4), ('coco', 11.6, -3.6, 2, -8), ('june', 15.6, 4.3, 3, 9), ('luna', 16.9, 1.1, 1, 0), ('finn', 17.5, -1.4, 0, -4), ('coco', 19.0, 3.2, 3, 5), ('kip', 20.4, -3.6, 2, -5)): stand([KD[f][0]['surfer-%s_LOD0' % k]], at(t, s), face_ + a, 1)
camera(on(at(1.0, -.3), 2.0), on(at(9.6, .1), 1.12), 36); render()
