# The way to beat him: the car has just hit him, and he rolls back through his friends
# PLACE 1 230
surfers([('Surfer_Blasted', f) for f in (3, 5, 8, 11)] + [('Surfer_Slip', f) for f in (8, 13)], big=()); HE = ours('Tire_Hit', int(os.getenv('F', '34')))
p, d, n = road(PL[0], PL[1]); bp = on(p + d * 1.5 + n * .2); buggy(bp, yaw(-d) - 4, 3, 0); cam = on(p + d * 3.6 - n * 7.6, 1.9)
hp_ = on(p - d * 2.6 - n * .2); put([HE[0]['surfer-tire_LOD0']], Matrix.Translation(hp_ + Z * .10) @ T(r=(0, 0, yaw(d) - 14)))
for a, s_, z, c, t in ((-4.2, -2.2, .9, ('Surfer_Blasted', 5), 20), (-5.2, 1.5, 1.5, ('Surfer_Blasted', 8), -60), (-6.8, -1.0, .5, ('Surfer_Blasted', 11), 80), (-3.2, 2.7, .25, ('Surfer_Slip', 8), 30), (-6.0, -3.6, 0, ('Surfer_Slip', 13), -30)):
    q = on(p + d * a + n * s_, z); put(ACTS[c], Matrix.Translation(q) @ T(r=(0, 0, yaw(d) + t)))
crowd(p - d * 8.5, -d, 44, 6.2, 20, look=tuple(bp), bigs=0); camera(cam, on(p - d * 1.6 - n * .3, 1.15), 27); render()
