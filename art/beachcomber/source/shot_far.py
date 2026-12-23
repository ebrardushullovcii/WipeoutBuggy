"""Him in the desert and at the dam: shot_far.py desert | dam [percent] [samples]. The scenes come from ../../surfers/crowd-desert and crowd-dam (shots.py); maps and crowds are only read. The dam needs the finished map, ../../map-dam/map-dam.blend."""
import os, sys
HOME_ = os.path.dirname(os.path.abspath(__file__)); OURS = os.path.dirname(HOME_); a = sys.argv[sys.argv.index('--') + 1:]; WHERE = a[0]; CROWD = os.path.join(os.path.dirname(OURS), 'surfers', 'crowd-' + WHERE, 'source'); os.makedirs(OURS + '/work', exist_ok=True)
os.environ.setdefault('DEV', 'CPU'); os.environ.setdefault('DAM', os.path.join(os.path.dirname(OURS), 'map-dam', 'map-dam.blend')); sys.path.insert(0, CROWD); sys.argv = [sys.argv[0], '--', 'lineup'] + a[1:]; __file__ = os.path.join(CROWD, 'shots.py'); t = open(__file__, encoding='utf8').read()
def swap(old, new):
    global t; assert t.count(old) == 1, old; t = t.replace(old, new)
def him(clip, f, size, f_, l_, turn):
    """One frozen Beachcomber, 10% bigger like all new enemies."""
    want = ['surfer-beachcomber_LOD0', 'spoon_neck_LOD0', 'lamp_on_LOD0', 'sack_%d_LOD0' % size]
    with bpy.data.libraries.load(OURS + '/beachcomber-%s.blend' % WHERE) as (x, y): y.objects = [n for n in x.objects if n in want or n == 'surfer-crowd']; y.actions = [clip]
    o = [q for q in y.objects if q]; [S.collection.objects.link(q) for q in o]; r = next(q for q in o if q.type == 'ARMATURE'); r.animation_data_create(); r.animation_data.use_nla = False; r.animation_data.action = y.actions[0]; r.animation_data.action_slot = y.actions[0].slots[0]; S.frame_set(f); [(setattr(q, 'hide_render', False), setattr(q, 'hide_viewport', False), q.hide_set(False)) for q in o]; bpy.context.view_layer.update(); d_ = bpy.context.evaluated_depsgraph_get(); ms = [bpy.data.meshes.new_from_object(q.evaluated_get(d_)) for q in o if q.type == 'MESH']
    w = ground(f_, l_); n = (ground(f_ - .8, l_) - ground(f_ + .8, l_)).cross(ground(f_, l_ - .8) - ground(f_, l_ + .8)).normalized(); n = n if n.z > 0 else -n; G = V((0, 0, 1)).rotation_difference(n).to_matrix().to_4x4()
    for q in o: bpy.data.objects.remove(q)
    for m in ms: b = bpy.data.objects.new('him', m); S.collection.objects.link(b); b.matrix_world = Matrix.Translation(w) @ G @ Matrix.Rotation(face + turn, 4, 'Z') @ Matrix.Scale(1.1, 4)
def lineup():
    s = 7.5 if WHERE == 'dam' else 0      # past a tuft of grass
    him('Comb_Run', 10, 2, s + 9.2, .55, .30); him('Comb_Flee', 17, 4, s + 12.2, 3.2, -.75)
    for k, clip, f, f_, l_, turn in (('kip', 'Run', 5, 10.6, -1.75, .12), ('june', 'Run', 10, 14.2, 1.2, -.08), ('luna', 'Run', 14, 13.6, -3.6, .1), ('bo', 'Run', 1, 16.4, -1.2, 0), ('coco', 'Run', 5, 18, 2.9, 0), ('finn', 'Run', 14, 20, -4.2, .1), ('kip', 'Run', 14, 22, .6, 0), ('june', 'Run', 1, 24.5, -2.4, 0), ('luna', 'Run', 10, 26, 3.4, 0)): put(frozen(k, 0, clip, f), ground(s + f_, l_), face + turn)
    b = at(s + 9.5, 0).z; final(OURS + '/work/%s.png' % WHERE, V((x0, y0, 0)) + F * (s + 2.6) + V((0, 0, at(s + 2.6, 0).z + 1.60)), V((x0, y0, b + 1.32)) + F * (s + 11) + L * .55, 35, (1600, 1000))
i = t.index("    for i, (k, f, turn) in enumerate(zip(('june'"); j = t.index("else:\n    with bpy.data.libraries.load(os.path.join(ART, 'hero-buggy'"); t = t[:i] + "    lineup()\n" + t[j:]
if WHERE == 'dam': swap("GROUND = S.objects['Dam • ground']", "GROUND = S.objects['Dam • ground']; [setattr(o, 'hide_render', True) for o in S.objects if o.name.startswith(('Lake • jade preview', 'Ultimate wave'))]      # the finished map opens with the lake still full, and this street is dry later on")
exec(compile(t, 'crowd shots', 'exec'))
