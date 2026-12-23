"""One pop bursts over the ones beside him, two others still stand. Run by stage.py."""
exec(open(HERE + '/scene_common.py', encoding='utf8').read())
stretch(3, 430, back=9.4, side=3.0, up=5.6, look=(11, .2, 1.9))
hero, holes = [], []
for m, s_, l, fl, c_, f, w in ((8.6, -3.4, 'june', 'Lagoon', 'Surfer_IcePop', 5, -12), (14.5, 4.2, 'coco', 'Melon', 'Surfer_IcePop', 14, 10)):
    p = road(m, s_)[0]; popsicle(facing(p, CAM, yaw=w), l, fl, c_, f); hero.append((p + Z * 1.9, 1.35)); holes.append((m, s_, .8)); _near.append((p.copy(), l))
g = road(9.4, .7)[0]; M = facing(g, CAM, yaw=8); place(still(BITS, 'IcePopBits_Tropical', 'IcePopBits_Burst', 10), M)
kid(M @ Matrix.Translation((0, .1, .55)), 'Wipeout_A', 8)
for a, d, c_, f in ((-100, 2.0, 'Wipeout_B', 9), (95, 2.2, 'Wipeout_C', 9), (150, 2.3, 'Wipeout_A', 10), (-150, 2.4, 'Wipeout_C', 7), (180, 3.0, 'Hit', 7)):
    t = M.to_euler().z + radians(a); q_ = on(g.x + math.sin(t) * d, g.y - math.cos(t) * d); kid(facing(q_, g, yaw=0) @ Matrix.Translation((0, 0, .25)), c_, f)
crowd(170, holes + [(9.4, .7, 3.5)], hero + [(g + Z * 2.2, 2.6)], near=9, far=62)
HI = on(*road(11, 0)[0].xy, 0)
views('bursting', high=20)
