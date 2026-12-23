# Beach stage pictures, run by shots.py. Same set and light as the buggy's own pictures.
car = D.collections['HERO BUGGY']; car.hide_render = NAME != 'hero'; stage = D.objects['Shoreline • turntable']
RZ = lambda d: Matrix.Rotation(radians(d), 4, 'Z')


def face(loc, k=1.35): stage.rotation_euler.z = math.atan2(loc[0], -loc[1]); stage.scale = (k, k, k)


if NAME == 'hero':
    truck(who='dj-coconut', steer=-16, number=37); L = (5.2, -8.3, 3.0); car.hide_render = True; camera(L, (.05, .1, 1.30), 57, 8, 7.8); face(L)
elif NAME == 'side': truck(); L = (12.0, 0, 2.2); camera(L, (0, .1, 1.35), 62, 8); face(L)
elif NAME == 'face': truck(who='sir-floats', at=None, steer=12); L = (-2.2, -6.2, 2.1); camera(L, (0, -1.2, 1.30), 52, 6, 4.8); face(L)
elif NAME == 'back': truck(who='lucky-lou', number=37); L = (0, 9.4, 4.7); camera(L, (0, .4, 1.32), 52, 8); face(L)
elif NAME == 'organ': truck(who='tina-torque', at=3.62, number=99); L = (-2.7, 6.2, 3.15); camera(L, (0, 1.95, 1.72), 52, 6, 4.9); face(L)
elif NAME.startswith('driver:'): truck(who=NAME[7:], frame=13, at=None, steer=-10); L = (-1.9, -4.6, 2.65); camera(L, (-.10, .42, 1.66), 60, 5, 4.9); face(L)
elif NAME.startswith('weapons'):
    truck(parts=['Speakers', 'WaveTaps', 'WhaleSignal', 'Mortar', 'Octopus', 'Rex'], at=None); L = (-5.0, 7.6, 4.8) if 'back' in NAME else (5.4, -8.2, 4.2); camera(L, (0, .1, 1.7), 47); face(L)
render()
