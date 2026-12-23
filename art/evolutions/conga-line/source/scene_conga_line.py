"""You lead the longest conga line in the world. Run by stage.py. VIEW=driver takes the game's own camera behind the car, 6.6 m back and 2.9 m up."""
CL = HOME + '/conga-line.blend'
DRIVER = os.getenv('VIEW') == 'driver'


def piece(f, mesh, clip=None, frame=1):
    """still(), for pieces that hang on a part with a place of its own"""
    me = still(f, mesh, clip, frame); o = lib(f)[mesh]; top = o
    if me.name.startswith('put '): return me
    while top.parent: top = top.parent
    a_ = o.find_armature()
    if a_:
        for t_ in a_.animation_data.nla_tracks: t_.mute = t_.name != clip
    else:
        for q_ in (o, *([o.parent] if o.parent else [])):
            if q_.animation_data:
                for t_ in q_.animation_data.nla_tracks: t_.mute = t_.name != clip
    LAB.frame_set(frame); dg = LAB.view_layers[0].depsgraph; w = lambda x: x.evaluated_get(dg).matrix_world
    me.transform((w(top).inverted() @ w(o)) @ (top.matrix_world.inverted() @ o.matrix_world).inverted()); me.name = 'put ' + me.name
    return me

FRAME = int(os.getenv('FRAME', '44'))
if DRIVER: stretch(3, 430, back=6.6, side=0, up=2.9, look=(12, 0, 1.7))
else: stretch(3, 430, back=9.6, side=1.2, up=3.5, look=(9, -1.7, 2.8))
SPOT = CM @ Matrix.Translation((-.80, .13, 2.0)) @ Matrix.Rotation(pi, 4, 'Z')
for mesh in ('CongaDrum_Mesh', 'CongaDrum_RoofArms'): place(piece(CL, mesh), SPOT)
# the giant flies ahead of the car, facing it. His drum is 3.4 m above the road, so the road below him stays free
AHEAD, UP = float(os.getenv('AHEAD', '25')), 3.4
p_ = road(AHEAD, 0)[0]
STAGE = facing(p_ + Z * UP, CAM, yaw=0)
place(piece(CL, 'CongaStage_Mesh'), STAGE)
place(piece(CL, 'Bandleader_Mesh', 'Bandleader_Conga', FRAME), STAGE @ Matrix.Translation((0, 0, .954)) @ Matrix.Scale(4, 4) @ Matrix.Translation((0, 0, -.584)))

# clips of the line, and where the head is, so the feathers can be stuck into the hair
look('kip', 'Run', 1)
for file in ('surfer-conga', 'breaker-conga'):
    with D.libraries.load(HOME + '/%s.blend' % file) as (x, y): y.actions = x.actions
    for a_ in y.actions: _ac[a_.name.split('.')[0]] = a_
HAIR = {'kip': (.02, 1.82), 'coco': (.02, 2.05), 'finn': (.0, 2.065), 'luna': (.0, 1.835), 'bo': (.02, 1.965), 'june': (.02, 2.07)}
_seen = {}


def dancer(name, action, lod, M):
    me = look(name, action, FRAME, lod, False)
    if (name, action) not in _seen:
        a_ = lib(CROWD)['surfer-%s_LOD%d' % (name, lod)].find_armature()
        for b in a_.pose.bones: b.matrix_basis = Matrix()
        a_.animation_data.action = _ac[action]; a_.animation_data.action_slot = _ac[action].slots[0]
        LAB.frame_set(FRAME); e = a_.evaluated_get(LAB.view_layers[0].depsgraph)
        _seen[name, action] = e.pose.bones['head'].matrix @ e.data.bones['head'].matrix_local.inverted()
    place(me, M)
    if lod < 2: place(still(CL, 'CongaPlume_Mesh' if lod == 0 else 'CongaPlume_LOD1'), M @ _seen[name, action] @ Matrix.Translation((0, HAIR[name][0], HAIR[name][1])))


# where the car has been: it came down the left side of the road and turned round
TRAIL = [(-2.0, -1.9), (-2.9, -2.8), (-2.6, -4.2), (-1.2, -5.1), (1, -5.5), (4, -5.9), (8.5, -6.0), (13, -5.0), (16.5, -2.4), (18.4, 1.0), (20.5, 4.4), (24, 6.2), (28, 5.6), (31.5, 3.0), (35, 0), (39, -2.0), (44, -2.0), (50, -.4), (57, .8)]
if DRIVER: TRAIL = [(-.6, -2.1), (-1.6, -2.9), (-1.2, -4.1), (.6, -4.8), (2.6, -5.1), (5, -5.2), (9, -4.4), (12.2, -2.4), (13.8, .6), (15.6, 3.6), (19, 5.2), (23, 4.8), (26.5, 2.4), (30, -.4), (34, -2.2), (39, -2.4), (45, -.8), (52, .5)]


def smooth(points, k=10):
    P = [V(points[0])] + [V(p) for p in points] + [V(points[-1])]
    for a, b, c, e in zip(P, P[1:], P[2:], P[3:]):
        for j in range(k):
            t = j / k
            yield .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3)


path = [V((p.x, p.y, 0)) for p in (road(a.x, a.y)[0] for a in smooth(TRAIL))]
run = [0]
for a_, b_ in zip(path, path[1:]): run.append(run[-1] + (b_ - a_).length)


def on_trail(d):
    i = next(k for k in range(1, len(run)) if run[k] >= d)
    t = (d - run[i - 1]) / (run[i] - run[i - 1])
    return path[i - 1].lerp(path[i], t)


q = random.Random(12)
order, d, k, HOLES = [], 0.0, 0, []
while d < run[-1] - 1.2 and k < 86:
    big = k in (16, 37, 58)
    if k: d += .70 + (.38 if big else 0) + (.30 if k - 1 in (16, 37, 58) else 0)
    p, ahead = on_trail(d), on_trail(max(0, d - .35))
    back_ = on_trail(d + .35)
    way = (ahead - back_).normalized()
    g = on(p.x, p.y)
    M = Matrix.Translation(g) @ Matrix.Rotation(math.atan2(way.y, way.x) + pi / 2, 4, 'Z')
    far = (g - CAM).length
    if big:
        L = lib(HOME + '/breaker-conga.blend'); place(still(HOME + '/breaker-conga.blend', 'Knuckles', 'Breaker_Conga', FRAME), M)
    elif far > 2.2: dancer(deal(g, q), 'Surfer_Conga_First' if k == 0 else 'Surfer_Conga', 0 if far < 20 else 1 if far < 38 else 2, M)
    order.append(g); k += 1
print('OUT line', k, 'dancers, %.0f m' % d, flush=True)


def near_line(p): return any((V((p.x, p.y, 0)) - V((g.x, g.y, 0))).length < 1.5 for g in order)


crowd(90, [], [], near=17, far=66, skip=near_line)
shots([('conga-line-driver' if DRIVER else 'conga-line', CAM, TGT, 22.2 if DRIVER else 24, -.32)])
