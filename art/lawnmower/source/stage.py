# Beach stage pictures, run by shots.py. Same set and light as the buggy's own pictures.
car = D.collections['HERO BUGGY']; car.hide_render = NAME != 'hero'; stage = D.objects['Shoreline • turntable']; px = (1600, 1000)
RZ = lambda d: Matrix.Rotation(radians(d), 4, 'Z')


def face(loc, k=1.35): stage.rotation_euler.z = math.atan2(loc[0], -loc[1]); stage.scale = (k, k, k)


def view(L, t, lens, f=8, focus=None): camera(L, t, lens, f, focus); face(L)


if NAME == 'hero': mower(RZ(0), 'nana-nitro', 10, steer=-16, blades=20); buggy(Matrix.Translation((-3.35, -.35, 0)) @ RZ(8)); view((4.4, -8.4, 2.6), (-1.15, 0, 1.02), 48, 8, 9.0)
if NAME == 'side': mower(who='tina-torque', blades=20); view((-10.5, 0, 1.7), (0, 0, 1.08), 72)
if NAME == 'rear': mower(who='captain-crumbs', blades=60); view((-3.9, 7.0, 2.6), (0, .15, 1.05), 60)
if NAME == 'face': mower(who='big-tuna', steer=12); view((1.35, -5.3, 1.75), (0, -.7, 1.08), 58, 7, 4.2)
if NAME == 'gnome': mower(who='pinchy', frame=13); view((-2.0, -1.55, 1.86), (-.18, -.52, 1.40), 62, 6)
if NAME == 'bag': mower(who='nana-nitro'); view((.95, 5.2, 1.9), (0, 1.2, 1.08), 72, 7, 3.5)
if NAME == 'full': mower(who='nana-nitro', full=1); view((.95, 5.2, 1.9), (0, 1.2, 1.12), 72, 7, 3.5)
if NAME == 'deck': mower(who=None, flap=30, blades=-8); view((3.2, -.62, .40), (.45, -.15, .27), 74, 9)
if NAME == 'chute': mower(who=None, flap=48, blades=20); view((-3.0, -2.2, 1.05), (-.55, -.15, .38), 58, 7)
if NAME == 'under': mower(Matrix.Translation((0, 0, .95)) @ Matrix.Rotation(radians(-16), 4, 'Y') @ Matrix.Rotation(radians(-14), 4, 'X'), None, drop=1, flap=50, blades=-62, lift=(-DN,) * 4); view((.15, -4.3, .25), (.02, -.1, 1.22), 62, 8)
if NAME.startswith('weapons'): mower(who='nana-nitro', parts=['SharkWasher', 'Cat', 'Flamingo', 'Octopus', 'SawFish', 'Snowman'] if 'back' not in NAME else ['ChumBucket', 'BabySeat', 'IroningBoard', 'Podium', 'Kennel', 'Ant_L']); L = (-4.6, 7.4, 3.6) if 'back' in NAME else (5.0, -7.8, 3.0); view(L, (0, .15, 1.15), 52)
if NAME == 'lods':
    for i, l in enumerate((0, 1, 2)): mower(Matrix.Translation((-3.2 + 3.2 * i, 0, 0)), None, lod=l)
    view((0, -14, 3.4), (0, 0, .95), 50, 0); px = (1600, 700)
render(px=px)
