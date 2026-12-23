"""QUIET! Everybody within 14 metres flies. Run by stage.py."""
exec(open(HERE + '/scene_common.py', encoding='utf8').read())
stretch(3, 430, back=9.4, side=3.0, up=5.6, look=(16, .4, 2.9))
g = road(19, 0)[0]; him = facing(g, CAM, yaw=6); piece(GN, HIM, 'Grandpa_Shout', 32, him)
for i in range(46):
    a = q.uniform(0, tau); d = q.uniform(5.2, 13.5); t = q.random()
    x_, y_ = g.x + math.cos(a) * d, g.y + math.sin(a) * d; w = V((x_, y_, 0)) - V((CAM.x, CAM.y, 0))
    if w.length < 13 or (V((x_, y_, 0)) - V((j.x, j.y, 0))).length < 4.5: continue
    z = 0 if t < .30 else q.uniform(.5, 2.8) * (1 - d / 22); u = V((x_, y_, height(x_, y_) + z))
    if hides(u + Z * .8, [(g + Z * 2.2, 2.0)]): continue
    face = math.atan2(-math.sin(a), -math.cos(a)) + pi / 2             # thrown backwards, still looking at him
    if t < .30: kid(Matrix.Translation(u) @ Matrix.Rotation(face, 4, 'Z'), 'Slide', 1 + q.randrange(24))
    else: kid(Matrix.Translation(u) @ Matrix.Rotation(face, 4, 'Z'), q.choice(('Wipeout_A', 'Wipeout_B', 'Wipeout_C')), q.randrange(7, 20))
crowd(120, [(19, 0, 15.0)], [(g + Z * 3, 3.2)], near=20, far=70)
HI = on(*g.xy, 0)
views('shout', high=34)
