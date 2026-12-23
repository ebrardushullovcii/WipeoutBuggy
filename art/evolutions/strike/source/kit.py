# The shared kit of the super weapons with an evolution's own small atlas, at the 24 frames a second of the car weapons. Metres, Z up, -Y forward.
# The model script sets ATLAS and runs this file. It's Catching uses it too.
import os
ART = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')); SUPER = os.path.join(ART, 'super-weapons', 'source')
def _shared(folder, name, start='', end=''):
    t = open(os.path.join(ART, folder, 'source', name), encoding='utf8').read(); return t[t.index(start):t.index(end) if end else None]
def _swap(t, *pairs):
    for a, b in pairs:
        assert a in t, 'the shared kit has changed: ' + a
        t = t.replace(a, b)
    return t
exec(_swap(_shared('super-weapons', 'kit.py'), ("'Super':'regions',", "'Super':'regions',ATLAS:'regions',"), ("MATS=['paint','glow','glass','water']", "MATS=['paint','glow','glass']"),
    ("P,O,W=img(ATLAS+'_Paint'),img(ATLAS+'_ORM','Non-Color'),img(SHEET)", "P,O,W=img(ATLAS+'_Paint'),img(ATLAS+'_ORM','Non-Color'),None"), ("+['M_Super_Water']", ""), ("/4096", "/2048"), ("render.fps=30", "render.fps=24"),
    ("os.path.join(os.path.dirname(ROOT),folder,file)", "os.path.join(ART,folder,file)"), ("os.path.join(os.path.dirname(ROOT),'surfers'", "os.path.join(ART,'surfers'")))
exec(_shared('super-weapons', 'pinball.py', '# ------------------------------------------------------------------ helpers', 'STRIPE=(('))
exec(_shared('last-weapons', 'kit.py', 'def reach(', 'def walls('))     # two-bone arms
E_ = lambda x=0, y=0, z=0: Euler([radians(a) for a in (x, y, z)]).to_matrix().to_4x4()
TR = lambda *p: Matrix.Translation(V(p[0]) if len(p) == 1 else V(p))
tiny = Matrix.Scale(.002, 4)
def grid(b, G, sw, uv, out, ws=None):
    # a sheet of points. uv(row, column, column of the face) in the region sw(row, column)
    v0, f0 = len(b.v), len(b.f); I = [[b.vt(p, ws(i, j) if ws else None) for j, p in enumerate(r)] for i, r in enumerate(G)]
    for i in range(len(G) - 1):
        for j in range(len(G[0]) - 1): b.fc([I[i][j], I[i][j + 1], I[i + 1][j + 1], I[i + 1][j]], sw(i, j) if callable(sw) else sw, [uv(i, j, j), uv(i, j + 1, j), uv(i + 1, j + 1, j), uv(i + 1, j, j)] if uv else None)
    b.close(v0, f0, out)
def surfer_file(clips, file):
    # new clips on the shared 20-bone skeleton of the surfers, for every look in the crowd. clips: name -> (frames, function, lowest point per frame or None for free flight)
    global COL
    import sys; keep, sys.argv = sys.argv, ['x']; NS = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}; exec(open(NS['__file__'], encoding='utf8').read(), NS); sys.argv = keep; globals()['pose'] = NS['pose']
    bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/surfer.blend', load_ui=False); D = bpy.data; S = bpy.context.scene; S.render.fps = 24; arm = next(o for o in D.objects if o.type == 'ARMATURE'); arm.animation_data_clear(); kip = next(o for o in D.objects if o.name.startswith('Kip'))
    for o in list(D.objects):
        if o not in (arm, kip): D.objects.remove(o, do_unlink=True)
    for a in list(D.actions): D.actions.remove(a)
    new_mouth(); COL = S.collection
    def lowest():
        bpy.context.view_layer.update(); e = kip.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); z = min((e.matrix_world @ v.co).z for v in m.vertices); e.to_mesh_clear(); return z
    def play(fn, low):
        def f_(f):
            fn(arm, f)
            if low is not None: p = arm.pose.bones['pelvis']; p.location = p.location + p.bone.matrix_local.to_3x3().transposed() @ V((0, 0, low(f) - lowest())); bpy.context.view_layer.update()
        return f_
    for n, (frames, fn, low) in clips.items():
        if arm.animation_data:
            for t in arm.animation_data.nla_tracks: t.mute = True
        S.frame_set(1); clip(arm, n, frames, play(fn, low), 1); print('OUT clip', n, frames, flush=True)
    for a in D.actions:
        a.use_fake_user = True
    rest(arm); S.world = S.world or D.worlds.new('World'); S.world.use_nodes = True; bg = S.world.node_tree.nodes['Background']; bg.inputs[0].default_value = (.6, .78, 1, 1); bg.inputs[1].default_value = .6
    for n, e, r in (('Key', 3.6, (.8, 0, -.6)), ('Rim', 2, (-1, 0, .35))): l = D.lights.new(n, 'SUN'); l.energy = e; l.angle = .2; q = D.objects.new(n, l); COL.objects.link(q); q.rotation_euler = r
    S.frame_end = 25; arm.animation_data.nla_tracks[0].mute = False; bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
    TD = {'__name__': 'tidy', '__file__': 'x'}; exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), TD); TD['tidy_save'](ROOT + '/%s.blend' % file)
    bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); kip.select_set(True)
    bpy.ops.export_scene.gltf(filepath=ROOT + '/%s.glb' % file, export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True); print('OUT saved', file)
