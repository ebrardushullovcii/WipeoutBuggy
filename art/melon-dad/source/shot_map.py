"""Him on the other two maps: shot_map.py desert|dam [percent] [samples]. Borrows the scene "lineup" of ../../surfers/crowd-desert and crowd-dam. The maps are only read. The PNG goes to work/"""
import os, sys
OURS = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); where = sys.argv[1]; rest = sys.argv[2:]; os.makedirs(OURS + '/work', exist_ok=True)
CROWD = os.path.join(os.path.dirname(OURS), 'surfers', 'crowd-' + where, 'source'); sys.path.insert(0, CROWD); sys.argv = ['shots.py', '--', 'lineup'] + rest; __file__ = os.path.join(CROWD, 'shots.py'); os.environ['DEV'] = 'CPU'
if where == 'dam': os.environ.setdefault('DAM', os.path.join(os.path.dirname(OURS), 'map-dam', 'map-dam.blend'))
t = open(__file__, encoding='utf8').read()
def swap(old, new):
    global t; assert t.count(old) == 1, (t.count(old), old); t = t.replace(old, new)
def ice(file, names, clip, f):
    # frozen meshes on a frame of a clip
    D = bpy.data
    with D.libraries.load(OURS + '/%s.blend' % file) as (a, b): b.objects = [n for n in a.objects if n in names or n in ('surfer-crowd', 'MelonSplatRig', 'MelonsFallRig')]; b.actions = [n for n in a.actions if n == clip]
    m = [o for o in b.objects if o.type == 'MESH']
    r = next(o for o in b.objects if o.type == 'ARMATURE' and any(q.parent == o for q in m)); [S.collection.objects.link(o) for o in [r] + m]; r.animation_data or r.animation_data_create(); r.animation_data.use_nla = False; r.animation_data.action = b.actions[0]; r.animation_data.action_slot = b.actions[0].slots[0]; S.frame_set(f); bpy.context.view_layer.update(); g = bpy.context.evaluated_depsgraph_get()
    for o in m: o.hide_viewport = False; o.hide_set(False)
    bpy.context.view_layer.update(); q = [D.meshes.new_from_object(o.evaluated_get(g)) for o in m]; D.batch_remove(list(b.objects)); return q
def stand(ms, w, turn=0, k=1.1, tip=(0, 0)):
    for m in ms: o = bpy.data.objects.new(m.name, m); S.collection.objects.link(o); o.location = w; o.rotation_euler = (radians(tip[0]), radians(tip[1]), face + turn); o.scale = (k,) * 3
def scene():
    P = ['surfer-dad_LOD0', 'basket_LOD0', 'basket_melons_LOD0', 'melon_hand_LOD0']; him = 'melon-dad-' + where; W = 'melons-' + where
    stand(ice(him, P, 'Dad_Throw', 26), ground(13.4, 1.15), .30); stand(ice(him, P + ['wink_LOD0'], 'Dad_Aim', 15), ground(18.5, -2.6), -.05); stand(ice(him, P[:3], 'Dad_Run', 4), ground(21.5, 4.6), .15); stand(ice(W, ['melon_splat_LOD0'], 'Splat', 25), ground(11.2, -1.75) + V((0, 0, .03)), .5, 1)
    with bpy.data.libraries.load(OURS + '/%s.blend' % W) as (a, b): b.meshes = ['melon_LOD0']
    stand([b.meshes[0]], ground(12.2, -.95) + V((0, 0, 3.05)), 0, 1, (40, 30))
    for k, f, l, a in (('luna', 16.2, .2, 1), ('kip', 17.0, 3.4, 5), ('bo', 19.5, .9, 10), ('june', 16.0, -4.4, 14), ('coco', 22, -.8, 5), ('finn', 23, 2.4, 1), ('kip', 24.5, -3.4, 10), ('luna', 26, 5.6, 14), ('bo', 26.5, .4, 5)): put(frozen(k, 0, 'Run', a), ground(f, l), face + .1)
line = next(l for l in t.splitlines() if l.startswith('    for i, (k, f, turn) in enumerate')); swap(line, '    scene()')
fin = next(l for l in t.splitlines() if l.startswith('    b = at(15.5, 0).z')); swap(fin, "    b = at(13.4, 0).z; e = V((x0, y0, b + 1.9)) + F * 4.6; final(OURS + '/work/%s.png' % where, e, V((x0, y0, b + 1.62)) + F * 13.4, 38, (1600, 1000))")
if where == 'dam': swap("GROUND = S.objects['Dam • ground']", "GROUND = S.objects['Dam • ground']; [setattr(o, 'hide_render', True) for o in S.objects if o.name.startswith(('Lake • jade preview', 'Ultimate wave'))]      # the map opens with the lake still full")
exec(compile(t, 'crowd shots', 'exec'))
print('RESULT', where)
