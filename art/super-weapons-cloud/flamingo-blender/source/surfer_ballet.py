# What the Flamingo blender does to a surfer: he leaves in a tutu, twirling, and it turns out he is good at it.
# One clip on the shared 20-bone skeleton and the tutu, skinned to it, so every look in the crowd can wear it. python run.py surfer_ballet.py -> surfer-ballet.blend and .glb
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/flamingo_blender.py', encoding='utf8').read())
_a = sys.argv; sys.argv = ['x']; NS = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}; exec(open(NS['__file__'], encoding='utf8').read(), NS); sys.argv = _a; pose = NS['pose']
bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/surfer.blend', load_ui=False); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); arm.animation_data_clear(); kip = next(o for o in bpy.data.objects if o.name.startswith('Kip'))
for o in list(bpy.data.objects):
    if o not in (arm, kip): bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
materials(); new_mouth(); S = bpy.context.scene; S.render.fps = 30; COL = S.collection
def twirl(f):
    # one full turn on tiptoe: arms in a wreath over the head, one foot at the other knee, eyes on the audience as long as he can
    t = (f - 1) / 24; w = tau * t; th = 360 * t; hd = max(-62, min(62, (spot(t) - th + 180) % 360 - 180)); k = .06 * sin(2 * w)
    pose(arm, (-3, 3 * sin(w), th), (0, 0, .10), (-4, 0, 0), (-8, 0, 0), (-6, 4 * sin(w), hd), ua=((-.62, -.02, .80 + k), (.62, -.02, .80 + k)), fa=((.16, -.10, 1), (-.16, -.10, 1)), hand=((0, 50, 0), (0, -50, 0)),
         th=((-.02, -.02, -1), (.88, -.30, -.42)), ca=((-.02, .03, -1), (-.86, .10, -.50)), foot=((58, 0, 0), (62, 0, 0)))
    bpy.context.view_layer.update(); e = kip.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); z = min((e.matrix_world @ v.co).z for v in m.vertices); e.to_mesh_clear(); p = arm.pose.bones['pelvis']; p.location = p.location + p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, .02 - z))
def tutu(name, lite):
    b = B(); b.bone = 'pelvis'; z = .80; n = 14 if lite else 56
    if lite: tulle(b, z + .02, z + .02, .20, .74, 7, .03, 'tulle', 'plume', 14 * 1, l=1, d=.018)
    else:
        tulle(b, z + .03, z + .03, .20, .76, 8, .035, 'tulle', 'plume', n, l=2, d=.016); tulle(b, z - .01, z - .06, .20, .66, 7, .03, 'tuluf', 'satin', 48, 1, l=1, d=.014)
        w = lambda h, x, y: ((0, -.008, z + h), X * x, Y * y)     # sits on the hips and hugs the waist, which all six looks share
        b.loft([w(.012, .205, .188), w(.024, .222, .204), w(.040, .216, .198), w(.066, .172, .152), w(.112, .164, .146)], 'satin', 20); b.loft([w(.104, .168, .150), w(.112, .176, .158), w(.124, .174, .156), w(.130, .150, .130)], 'satindk', 20); bow(b, T((0, .19, z + .09), (0, 0, 180)), .17)
    return b.make(name, rig=arm, sharp=55)
tutu('Extra_Tutu', 0); tutu('Extra_Tutu_LOD1', 1)
S.frame_set(1); clip(arm, 'Surfer_Pirouette', 25, twirl, 1); rest(arm); ch = [o for o in bpy.data.objects if o.name.startswith('Extra')]
for o in ch: print('OUT', o.name, tris(o)); o.hide_render = o.name.endswith('LOD1'); o.hide_set(o.hide_render)
for a in bpy.data.actions: a.use_fake_user = True
if not S.world: S.world = bpy.data.worlds.new('World')
S.world.use_nodes = True; bg = S.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.6, .78, 1, 1); bg.inputs[1].default_value = .6
for n, e, r in (('Key', 3.6, (.8, 0, -.6)), ('Rim', 2, (-1, 0, .35))): l = bpy.data.lights.new(n, 'SUN'); l.energy = e; l.angle = .2; q = bpy.data.objects.new(n, l); COL.objects.link(q); q.rotation_euler = r
S.frame_end = 25; arm.animation_data.nla_tracks[0].mute = False; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
TD = {'__name__': 'tidy', '__file__': 'x'}; exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), TD); TD['tidy_save'](ROOT + '/surfer-ballet.blend')
for o in ch: o.hide_set(False)
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in [arm] + ch]
bpy.ops.export_scene.gltf(filepath=ROOT + '/surfer-ballet.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO'); print('OUT saved surfer-ballet')
