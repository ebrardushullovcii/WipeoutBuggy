# Beach stage pictures, run by shots.py. Same set and light as the buggy's own pictures.
car = D.collections['HERO BUGGY']; car.hide_render = NAME != 'hero'; stage = D.objects['Shoreline • turntable']
RZ = lambda d: Matrix.Rotation(radians(d), 4, 'Z')


def face(loc, k=1.35): stage.rotation_euler.z = math.atan2(loc[0], -loc[1]); stage.scale = (k, k, k)


if NAME == 'hero':
    # next to the buggy, so the size shows
    truck(RZ(0), 'nana-nitro', 10, steer=-16, rear=5)
    e = D.objects.new('b', None); ACT.objects.link(e); e.instance_type = 'COLLECTION'; e.instance_collection = car; e.matrix_world = Matrix.Translation((-4.3, -.9, 0)) @ RZ(8)
    for c in S.collection.children:
        if c == car: S.collection.children.unlink(c)
    car.hide_render = False; L = (4.9, -9.6, 3.0); camera(L, (-.95, 0, 1.40), 46, 7, 9.2); face(L)
elif NAME == 'side': truck(); L = (12.4, 0, 2.2); camera(L, (0, 0, 1.55), 60, 8); face(L)
elif NAME == 'face': truck(who='big-tuna'); L = (-2.3, -7.4, 2.75); camera(L, (0, -1.5, 1.90), 58, 6, 5.0); face(L)
elif NAME == 'garage': truck(); L = (0, -10.5, 2.3); camera(L, (0, 0, 1.55), 58, 8); face(L)
elif NAME in DRIVERS:
    s = 1 if NAME in ('captain-crumbs', 'dj-coconut') else -1; truck(who=NAME, frame=13, steer=-10 * s); L = (-1.9, -5.6, 3.35); camera(L, (-.12, .1, 2.30), 58, 5, 5.2); face(L)
elif NAME.startswith('weapons'):
    truck(parts=['WaveTap_L', 'WaveTap_R', 'ChumBucket', 'BeachBlaster', 'Mortar', 'DuckDispenser', 'Catcher', 'Washer', 'Tuba', 'WhaleSignal', 'Rex', 'HotSauce']); L = (-5.6, 8.6, 5.2) if 'back' in NAME else (5.8, -9.0, 4.6); camera(L, (0, .1, 1.95), 50); face(L)
elif NAME == 'suspension':
    # in the air, at rest, landing
    for i, k in enumerate((dict(lift=(-DN,) * 4, flaps=0), dict(), dict(lift=(UP,) * 4, jaw=14, ten=.10, flaps=55))):
        up = (.75, 0, -UP)[i]; truck(Matrix.Translation((-4.6 + 4.6 * i, .5 * abs(i - 1), up)) @ RZ((26, 0, -26)[i]), ('captain-crumbs', 'nana-nitro', 'dj-coconut')[i], 10, **k)
    L = (0, -17, 2.7); camera(L, (0, 0, 1.75), 44); face(L, 1.9)
render(px=(1600, 800) if NAME == "suspension" else (1600, 1000))
