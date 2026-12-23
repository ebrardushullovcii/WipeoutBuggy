# He comes down the road at the camera, with a rubber surfer and the crowd around him
# PLACE 1 230
surfers([], big=()); HE = ours('Tire_Roll', 1); RU = cast('rubber', ['surfer-rubber_LOD0'], 'Rubber_Run', 8, ART + '/new-enemies')
p, d, n = road(PL[0], PL[1]); cam = on(p + d * 7.2 - n * 3.6, 1.35); at = lambda a, s_: on(p + d * a + n * s_)
put([HE[0]['surfer-tire_LOD0']], Matrix.Translation(at(.9, .5)) @ T(r=(0, 0, yaw(d) - 40))); put([RU[0]['surfer-rubber_LOD0']], Matrix.Translation(at(-1.6, -2.3)) @ T(r=(0, 0, yaw(d) + 8), s=1.1))
for a, s_, r in ((.2, 3.3, 6), (-1.4, 1.7, -8), (-3.4, -.6, 10), (-.9, 4.3, 0), (-3.2, -4.6, 12)): put(ran.choice(KIDS), Matrix.Translation(at(a, s_)) @ T(r=(0, 0, yaw(d) + r)))
crowd(p - d * 4.0, -d, 46, 6.4, 22, look=tuple(cam), bigs=0); camera(cam, on(p - n * .55, 1.45), 30); render()
