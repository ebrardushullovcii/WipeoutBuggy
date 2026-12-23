"""Large pictures of single pieces on a plain background: python studio.py <folder> [view ...] [px] -> <folder>/work/studio-<view>.png
The views stand in <folder>/source/views.py. LOD=1 or 2 shows the lighter versions."""
import os
import sys
from math import *

import bpy
from mathutils import Matrix, Vector as V

EVO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); ART = os.path.dirname(EVO)
FOLDER = sys.argv[1]; HOME = os.path.join(EVO, FOLDER); OUT = os.path.join(HOME, 'work'); os.makedirs(OUT, exist_ok=True)
WANT = [a for a in sys.argv[2:] if not a.isdigit()]; PX = next((int(a) for a in sys.argv[2:] if a.isdigit()), 1600); LOD = os.getenv('LOD')
X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); I4 = Matrix(); LIB = {}; ACTIONS = {}
T = lambda x=0, y=0, z=0, turn=0, k=1: Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, 'Z') @ Matrix.Scale(k, 4)


def lib(file):
    if file not in LIB:
        with bpy.data.libraries.load(os.path.join(ART, file + '.blend')) as (a, b): b.objects = a.objects; b.actions = a.actions
        LIB[file] = {o.name.split('.')[0]: o for o in b.objects if o}
        for o in LIB[file].values():
            if o.type in ('MESH', 'ARMATURE', 'EMPTY'):
                LAB.collection.objects.link(o)
                if o.parent is None: o.location = (0, 0, 0)
        for a in b.actions: ACTIONS.setdefault(a.name.split('.')[0], a)
    return LIB[file]


def freeze(o, M):
    dg = LAB.view_layers[0].depsgraph; r = o
    while r.parent: r = r.parent
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); me.transform(r.matrix_world.inverted() @ o.matrix_world)
    n = bpy.data.objects.new('p', me); STAGE.collection.objects.link(n); n.matrix_world = M; return n


def piece(file, mesh, clip=None, frame=1, M=I4):
    L = lib(file)
    if LOD and mesh.replace('_Mesh', '') + '_LOD' + LOD in L: mesh = mesh.replace('_Mesh', '') + '_LOD' + LOD
    o = L[mesh]; a = o.find_armature()
    for q in L.values():
        if q.animation_data and (q == a or clip and any(clip == t.name for t in q.animation_data.nla_tracks)):
            for t in q.animation_data.nla_tracks: t.mute = t.name != clip
    LAB.frame_set(frame); return freeze(o, M)


def bone(file, rig, clip, frame, name):
    a = lib(file)[rig]
    for t in a.animation_data.nla_tracks: t.mute = t.name != clip
    LAB.frame_set(frame); r = a.evaluated_get(LAB.view_layers[0].depsgraph); b = r.data.bones[name]; return r.pose.bones[name].matrix @ b.matrix_local.inverted() @ Matrix.Translation(b.head_local)


def surfer(name, clips, clip, frame, M):
    """One of the six looks without a board. clips: the file with the clip."""
    lib(clips); o = lib('surfers/crowd/surfer-crowd')['surfer-%s_LOD%s' % (name, LOD or 0)]; a = o.find_armature(); a.animation_data_create(); a.animation_data.use_nla = False
    a.animation_data.action = ACTIONS[clip]; a.animation_data.action_slot = ACTIONS[clip].slots[0]; LAB.frame_set(frame); n = freeze(o, M); g = o.vertex_groups['board'].index
    import bmesh
    bm = bmesh.new(); bm.from_mesh(n.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[v.index] for v in o.data.vertices if any(w.group == g and w.weight > .5 for w in v.groups)], context='VERTS'); bm.to_mesh(n.data); bm.free(); return n


def upright(M): return Matrix.Translation(M.translation) @ M.to_quaternion().to_matrix().to_4x4()


LOOKS = ('kip', 'coco', 'finn', 'luna', 'bo', 'june')
exec(open(os.path.join(HOME, 'source', 'views.py'), encoding='utf8').read())       # VIEWS = {name: (function, azimuth, height, margin[, (middle, size, width : height)])}


def P(az, el): a, e = radians(az), radians(el); return V((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))


def soft(target, size, az, el, energy, colour, width):
    v = P(az, el); l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * width; l.energy = energy * size * size; l.color = colour
    o = bpy.data.objects.new('L', l); STAGE.collection.objects.link(o); o.location = target + v * size * 2.2; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()


for name in WANT or VIEWS:
    bpy.ops.wm.read_factory_settings(use_empty=True); LIB.clear(); ACTIONS.clear(); STAGE = s = bpy.context.scene; LAB = bpy.data.scenes.new('lab'); LAB.render.fps = 24
    make, az, el, margin, *crop = VIEWS[name]; crop = crop and crop[0]; make(); bpy.context.view_layer.update(); v = P(az, el); q = (-v).to_track_quat('-Z', 'Y').to_matrix(); right, up = q @ X, q @ Y
    pts = [o.matrix_world @ p.co for o in s.objects for p in o.data.vertices]; a, b = [p.dot(right) for p in pts], [p.dot(up) for p in pts]; mid = sum(pts, V((0, 0, 0))) / len(pts)
    target = mid + right * ((min(a) + max(a)) / 2 - mid.dot(right)) + up * ((min(b) + max(b)) / 2 - mid.dot(up)); w_, h_ = max(a) - min(a), max(b) - min(b); aspect = max(.75, min(1.5, w_ / h_)); view = (max(w_, h_ * aspect) if aspect >= 1 else max(h_, w_ / aspect)) * margin
    if crop: target, view, aspect = V(crop[0]() if callable(crop[0]) else crop[0]), crop[1], crop[2]
    # floor and wall in one sweep, so there is no horizon
    n = 24; R_ = 60.; prof = [(-R_ * 2, 0)] + [(R_ + 30 * sin(t), 30 - 30 * cos(t)) for t in [pi / 2 * k / n for k in range(n + 1)]] + [(R_ + 30, 260)]
    g = bpy.data.meshes.new('floor'); g.from_pydata([(x, y, z) for y, z in prof for x in (-400, 400)], [], [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(len(prof) - 1)]); g.polygons.foreach_set('use_smooth', [True] * len(g.polygons))
    floor = bpy.data.objects.new('floor', g); s.collection.objects.link(floor); m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (.40, .50, .60, 1); p.inputs['Roughness'].default_value = .95; g.materials.append(m)
    floor.rotation_euler.z = radians(az); floor.location.z = min(p.z for p in pts) - .002 * view; floor.scale = (max(.05, view / 18),) * 3
    s.render.engine = 'CYCLES'; s.cycles.device = 'GPU' if os.getenv('GPU') else 'CPU'; s.cycles.samples = int(os.getenv('SPP', '32')); s.cycles.use_denoising = True; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .03; s.cycles.max_bounces = 6
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .55
    s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .32
    big = view * 1.3; soft(target, big, az - 42, 40, 38, (1, .95, .87), 1.0); soft(target, big, az + 58, 16, 13, (.80, .90, 1), 1.4); soft(target, big, az + 172, 46, 34, (1, 1, 1), .9)
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 85; cam.data.clip_end = 2000; cam.data.clip_start = .01
    cam.location = target + v * view * 85 / 36 * 1.03; cam.rotation_euler = q.to_euler(); s.render.resolution_x, s.render.resolution_y = (PX, int(PX / aspect)) if aspect >= 1 else (int(PX * aspect), PX); s.render.resolution_percentage = 100
    s.render.filepath = os.path.join(OUT, 'studio-%s%s.png' % (name, '_lod' + LOD if LOD else '')); bpy.ops.render.render(write_still=True); print('OUT studio', name, flush=True)
