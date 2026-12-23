"""Button held: the board bent back with a small Grandpa on it, and the arc and his ring of 16 m in the crowd. Run by stage.py."""
exec(open(HERE + '/scene_common.py', encoding='utf8').read())
stretch(3, 430, back=8.8, side=-3.9, up=5.0, look=(10, 1.4, .1))
seat = board('Board_Hold', 1); item(HIM, GRAN, 'Grandpa_Sleep', 38, seat, .25)
g = road(20, -2.4)[0]
marks(seat.translation + Z * .3, g, 16., 5.)
crowd(230, [(20, -2.4, 1.5)], [(g + Z * 1, .1)], near=9, far=70)
HI = on(*road(12, 0)[0].xy, 0)
views('hold', high=34)
