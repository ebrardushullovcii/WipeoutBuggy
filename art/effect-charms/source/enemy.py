"""What the effects do to the surfers, from close by. Run by studio.py: python studio.py enemy | feet | enemy-front"""
ART = os.path.dirname(os.path.dirname(HERE)); exec(open(HERE + '/wear.py').read()); show = bpy.context.scene.collection
def put(meshes, M):
    for m in meshes: o = bpy.data.objects.new('v', m); show.objects.link(o); o.matrix_world = M
def steps(x, y, n, k=1):        # wet footprints behind a surfer that walks towards -Y
    for i in range(n): put([ground('Footprint')], T((x + (.17 if i % 2 else -.17), y + .55 * i, .012), (0, 0, 6 if i % 2 else -6), k))
if name == 'enemy':
    put(worn('kip', 'Run', 4, True, ('note 1',)), T((-1.75, 0, 0), (0, 0, 14))); put(worn('coco', 'Hit', 5, False, ('spines',)), T((0, .1, .32), (0, 0, -42))); put(worn('bo', 'Run', 14, True, ('note 1', 'note 2', 'note 3')), T((1.85, 0, 0), (0, 0, -6)))
    steps(-1.9, .75, 4); steps(1.9, .7, 4); f['z'] = -1.0; shoot(name, 180, 4, (0, .2, 1.0), 6.0, 2.3, f)
elif name == 'heels':
    for i, (l, c, fr) in enumerate((('finn', 'Run', 1), ('june', 'Run', 7), ('luna', 'Hit', 9), ('kip', 'Idle', 1), ('bo', 'Run', 19), ('coco', 'Attack', 8))): put(worn(l, c, fr, True, (), i % 2, False), T((-1.0 * 2.5 + i, 0, 0), (0, 0, 150 + 12 * i)))
    f['z'] = -.35; shoot(name, 0, 8, (0, 0, .35), 6.4, 4.5, f)
else:
    for i, (l, c, fr) in enumerate((('finn', 'Run', 1), ('june', 'Run', 7), ('luna', 'Run', 13), ('kip', 'Idle', 1), ('bo', 'Run', 19), ('coco', 'Attack', 8))): put(worn(l, c, fr, True, (), board=False), T((-1.0 * 2.5 + i, 0, 0), (0, 0, 25 - 10 * i)))
    f['z'] = -.75; shoot(name, 0, 10, (0, 0, .75), 6.4, 3.2, f)
