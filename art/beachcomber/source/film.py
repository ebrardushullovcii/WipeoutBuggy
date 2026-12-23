"""A short film of all his movements, one after the other: film.py coast | desert | dam [part of parts, like 0 2, to share the work]. Frames go to ../work/film, ffmpeg puts them together (the line is in the README)."""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py'), encoding='utf8').read())
WHERE = ARGS[0]; PART, PARTS = map(int, ARGS[1:3]) if len(ARGS) > 2 else (0, 1); bpy.ops.wm.open_mainfile(filepath=ROOT + '/beachcomber%s.blend' % ('' if WHERE == 'coast' else '-' + WHERE), load_ui=False); D = bpy.data; S = bpy.context.scene; COL = S.collection; ARM = next(o for o in D.objects if o.type == 'ARMATURE'); M = {o.name: o for o in D.objects if o.type == 'MESH'}; ARM.animation_data_create(); ARM.animation_data.use_nla = False; ARM.rotation_mode = 'XYZ'
S.world = D.worlds.new('w'); studio(); S.cycles.device = 'CPU'; S.cycles.samples = 6; S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 3; S.render.use_persistent_data = True
W_ = [(-200, 0), (6, 0)] + [(6 + 8 * sin(radians(q)), 8 - 8 * cos(radians(q))) for q in range(5, 91, 5)] + [(14, 90)]; g = D.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in W_ for x in (-200, 200)], [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(W_) - 1)]); [setattr(q, 'use_smooth', True) for q in g.polygons]; m = D.materials.new('floor'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.62, .47, .30, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; g.materials.append(m); COL.objects.link(D.objects.new('floor', g))
c = D.cameras.new('c'); o = D.objects.new('c', c); COL.objects.link(o); S.camera = o; c.lens = 80; c.clip_end = 500; e = radians(9); v = V((0, -cos(e), sin(e))); o.location = V((0, 0, 1.30)) + v * 5.4 / (36 / 80); o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler(); S.render.resolution_x = 800; S.render.resolution_y = 500; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 94; os.makedirs(ROOT + '/work/film', exist_ok=True)
# clip, first and last frame, sack for a frame, how far he is turned
CUT = [('Comb_Run', 1, 36, lambda f: 2, 28), ('Comb_Run', 1, 36, lambda f: 2, 28), ('Comb_Attack', 1, 37, lambda f: 2, 40), ('Comb_Beep', 1, 60, lambda f: 2 if f < 48 else 3, 28), ('Comb_Full', 1, 73, lambda f: 4, 24), ('Comb_Flee', 1, 51, lambda f: 4, 40), ('Comb_Burst', 1, 91, lambda f: 4 if f < 18 else 0, 40)]; n = 0
for clip_, a, b, size, turn in CUT:
    ARM.animation_data.action = D.actions[clip_]; ARM.animation_data.action_slot = D.actions[clip_].slots[0]; ARM.rotation_euler = (0, 0, radians(turn))
    for f in range(a, b + 1, 2):
        n += 1
        if n % PARTS != PART: continue
        k = size(f); hand = clip_ == 'Comb_Burst' and f >= 57; mad = clip_ == 'Comb_Beep' and f < 26; show = {'surfer-beachcomber_LOD0', 'spoon_hand_LOD0' if hand else 'spoon_neck_LOD0', 'sack_%d_LOD0' % k if k else 'sack_burst_LOD0'} | ({'lamp_on_LOD0'} if f % (4 if mad else 16) < (2 if mad else 8) else set())
        for q in M.values(): q.hide_render = q.name not in show; q.hide_viewport = q.hide_render; q.hide_set(False)
        S.frame_set(f); S.render.filepath = ROOT + '/work/film/%04d.jpg' % n; bpy.ops.render.render(write_still=True)
print('RESULT', n, 'pictures')
