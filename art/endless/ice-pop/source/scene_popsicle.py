"""Popsicle: the front row froze, and everybody behind runs into them. Run by stage.py."""
exec(open(HERE + '/scene_common.py', encoding='utf8').read())
stretch(3, 430, back=9.4, side=3.0, up=5.6, look=(11, .2, 1.7))
who = [(7.4, 1.5, 'bo', 'Tropical', 'Surfer_IcePop', 4), (9.0, -2.4, 'luna', 'Lagoon', 'Surfer_IcePop_Bump', 7), (12.2, 4.0, 'finn', 'Melon', 'Surfer_IcePop', 15), (13.4, -.5, 'coco', 'Tropical', 'Surfer_IcePop_Bump', 3), (17.5, -4.6, 'june', 'Melon', 'Surfer_IcePop', 9), (19, 2.0, 'kip', 'Lagoon', 'Surfer_IcePop', 20)]
hero, holes = [], []
for i, (m, s_, l, fl, c_, f) in enumerate(who):
    p = road(m, s_)[0]; M = facing(p, CAM, yaw=(8, -14, 16, -6, 10, -12)[i]); popsicle(M, l, fl, c_, f); hero.append((p + Z * 1.9, 1.35)); holes.append((m, s_, .75)); _near.append((p.copy(), l))
for m, s_, a, f in ((10.4, -3.3, 'Wipeout_A', 14), (14.8, .5, 'Wipeout_B', 12), (8.7, 2.7, 'Hit', 8)):      # they were not looking
    p = road(m, s_)[0]; kid(facing(p, CAM), a, f); holes.append((m, s_, .9))
crowd(175, holes, hero, near=8, far=62)
HI = on(*road(12, 0)[0].xy, 0)
views('popsicle', high=20)
