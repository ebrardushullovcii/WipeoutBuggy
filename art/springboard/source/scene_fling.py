"""Let go: the board has just swung up, and Grandpa is on his way, already bigger. Run by stage.py."""
exec(open(HERE + '/scene_common.py', encoding='utf8').read())
stretch(3, 430, back=7.4, side=-5.2, up=3.5, look=(5, .6, 2.2))
seat = board('Board_Fling', 5)
s_, g = seat.translation + Z * .3, road(20, -2.4)[0]
def flight(t): return s_.lerp(g, t) + Z * 20 * t * (1 - t)
for t, size in ((.13, .5),):
    d = flight(t + .02) - flight(t); item(HIM, GRAN, 'Grandpa_Sleep', 38, facing(flight(t), CAM, yaw=-35, pitch=-24, roll=12), size)
marks(s_, g, 16., 5., arc=.22)
crowd(200, [(20, -2.4, 1.5)], near=9, far=70)
views('fling')
