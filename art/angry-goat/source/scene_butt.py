"""He hits: one surfer flies back the way he came, the rest have not understood yet. Grandpa sleeps on beside it. Run by stage.py."""
exec(open(HERE + '/scene_common.py', encoding='utf8').read())
stretch(3, 430, back=9.4, side=3.0, up=5.6, look=(13, .2, 1.9))
g, a = road(9.8, 1.2); far = road(22, 1.0)[0]
him = facing(g, far, yaw=62); piece(GOAT, HIM, 'Goat_Butt', 6, him)
hit = him @ V((.05, -2.0, 1.35)); star_at(hit + Z * .45 - (CAM - hit).normalized() * .5, .95)
d = (him.to_3x3() @ V((0, -1, 0))).normalized(); w = math.atan2(-d.y, -d.x) + pi / 2
for k, (m, up, clip_, f) in enumerate(((4.3, 1.7, 'Wipeout_A', 12), (8.0, .0, 'Slide', 9))):
    p = him.translation + d * m; kid(Matrix.Translation(V((p.x, p.y, height(p.x, p.y) + up))) @ Matrix.Rotation(w, 4, 'Z'), clip_, f)
s_ = road(19, 5.4)[0]; piece(GRAN, SLEEPER, 'Grandpa_Sleep', 62, facing(s_, CAM, yaw=-8))
crowd(150, [(9.8, 1.2, 3.0), (12.5, -1.6, 2.4), (15, -3.6, 2.2), (19, 5.4, 2.8), (14, 4.6, 2.0)], [(g + Z * 1.4, 1.9), (s_ + Z * 2.6, 2.2)], near=14, far=64)
HI = on(*road(16, 0)[0].xy, 0)
if SC == 'butt-close': shots([('butt-close', CAM, him.translation + Z * 1.5 + d * 1.3, 62, -.35)])
else: views('butt', high=24)
