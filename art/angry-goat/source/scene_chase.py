"""From behind, 30 metres away, in the middle of a crowd: can you still find him? Run by stage.py."""
exec(open(HERE + '/scene_common.py', encoding='utf8').read())
stretch(3, 430, back=9.4, side=3.0, up=5.6, look=(16, .2, 1.9))
g, a = road(21, .4); far = road(34, 2.5)[0]
piece(GOAT, HIM, 'Goat_Run', 5, facing(g, far))
crowd(170, [(21, .4, 2.0), (12, 0, 3)], [(g + Z * 1.5, 1.6)], near=14, far=66)
HI = on(*road(21, 0)[0].xy, 0)
views('chase', high=24)
