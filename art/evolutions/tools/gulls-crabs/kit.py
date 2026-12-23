"""Shared by the evolved seagulls and the evolved crabs: the modelling kit of more-weapons, with the larger atlas.

Use it with exec, like the kit it builds on. Set HOME to the folder of the evolution first. Metres, Z up, -Y forward, 24 fps.
"""
import os
import sys

sys.dont_write_bytecode = True
TOOLS = os.path.dirname(os.path.abspath(KIT))
ART = os.path.normpath(os.path.join(TOOLS, '..', '..', '..'))
WEAPONS = os.path.join(ART, 'more-weapons')
SET = 4
_main, __file__ = __file__, os.path.join(WEAPONS, 'source', 'kit.py')
_text = open(__file__, encoding='utf8').read()
exec(_text.replace("WORK=ROOT+'/work';os.makedirs(WORK,exist_ok=True)", "WORK=HOME+'/work'"))
__file__ = _main
import runpy

import numpy as np

REG = runpy.run_path(os.path.join(TOOLS, 'regions.py'))['R']
ROOT, SRC, D = HOME, os.path.join(HOME, 'source'), bpy.data
os.makedirs(WORK, exist_ok=True)


def materials():
    """Paint and glow, both on the same two maps."""
    def image(name, space):
        i = D.images.load(os.path.join(TOOLS, 'maps', name + '.png'), check_existing=True)
        i.colorspace_settings.name = space; i.pack()
        return i
    paint, orm = image('Evolved4_Paint', 'sRGB'), image('Evolved4_ORM', 'Non-Color')
    for k in ('paint', 'glow'):
        m = D.materials.new('M_Evolved4_' + k.title()); m.use_nodes = True; MAT[k] = m
        t = m.node_tree; b = t.nodes['Principled BSDF']
        a = t.nodes.new('ShaderNodeTexImage'); a.image = paint; a.location = (-700, 300)
        o = t.nodes.new('ShaderNodeTexImage'); o.image = orm; o.location = (-700, -50)
        s = t.nodes.new('ShaderNodeSeparateColor'); s.location = (-380, -50)
        t.links.new(a.outputs[0], b.inputs['Base Color']); t.links.new(o.outputs[0], s.inputs[0])
        t.links.new(s.outputs[1], b.inputs['Roughness']); t.links.new(s.outputs[2], b.inputs['Metallic'])
        if k == 'glow':
            t.links.new(a.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .55


def borrow(file, *names):
    """Meshes of a finished file, untouched, as copies in rest pose. Our own maps replace theirs, because they hold the same pictures."""
    with D.libraries.load(os.path.join(ART, file), link=False) as (a, b):
        b.objects = [n for n in a.objects if n in names]
    out = {}
    for o in b.objects:
        for s in o.material_slots:
            if s.material and s.material.name.startswith('M_Weapons4_'):
                s.material = MAT['glow' if 'Glow' in s.material.name else 'paint']
        out[o.name.split('.')[0]] = o
    return out


def join(name, parts, rig=None, par=None):
    """One mesh out of several objects, weights and all."""
    for o in D.objects: o.select_set(False)
    for o in parts:
        if not o.users_collection: COL.objects.link(o)
        o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = parts[0]; o.name = o.data.name = name
    o.parent = rig or par; o.matrix_parent_inverse = I4.copy(); o.matrix_basis = I4.copy()
    for m in list(o.modifiers): o.modifiers.remove(m)
    if rig: o.modifiers.new('Rig', 'ARMATURE').object = rig
    return o


ARTS = ('eyemad', 'five', 'grin', 'sign', 'tag')            # eyes, mouths and lettering are never thinned


def lighter(o, n, share):
    """A lighter version for the distance, on the same skeleton. Small loose bits go first, then the rest is thinned."""
    me = o.data.copy(); ob = D.objects.new(o.name.replace('_Mesh', '') + '_LOD%d' % n, me)
    o.users_collection[0].objects.link(ob); ob.parent = o.parent; ob.matrix_local = o.matrix_local.copy()
    want = int(tris(o) * share); small = SMALL * (1 if n == 1 else 2.2)
    bm = bmesh.new(); bm.from_mesh(me); uv = bm.loops.layers.uv[0]; mark = bm.verts.layers.int.new('keep')
    boxes = [REG[k] for k in ARTS]; seen = set(); gone = []
    for v0 in bm.verts:
        if v0 in seen: continue
        todo, island = [v0], []; seen.add(v0)
        while todo:
            v = todo.pop(); island.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen: seen.add(w); todo.append(w)
        art = False
        for f in {f for v in island for f in v.link_faces}:
            x = sum(l[uv].uv.x for l in f.loops) / len(f.loops) * 2048; y = (1 - sum(l[uv].uv.y for l in f.loops) / len(f.loops)) * 2048
            if any(a < x < a + w and b < y < b + h for a, b, w, h in boxes): art = True; break
        if art:
            for v in island: v[mark] = 1
        elif max(max(v.co[k] for v in island) - min(v.co[k] for v in island) for k in range(3)) < small: gone += island
    bmesh.ops.delete(bm, geom=gone, context='VERTS'); bm.to_mesh(me); bm.free()
    keep = [a.value for a in me.attributes['keep'].data]; r = want / max(1, tris(ob))
    if r < 1:
        g = ob.vertex_groups.get('thin') or ob.vertex_groups.new(name='thin')
        for i, k in enumerate(keep): g.add([i], (.0 if n == 1 else .55) if k else 1, 'REPLACE')
        bpy.context.view_layer.objects.active = ob
        m = ob.modifiers.new('d', 'DECIMATE'); m.vertex_group = 'thin'; m.ratio = r; m.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier='d'); ob.vertex_groups.remove(ob.vertex_groups['thin'])
    me.attributes.remove(me.attributes['keep'])
    clean(ob)
    a = o.find_armature()
    if a: ob.modifiers.new('Rig', 'ARMATURE').object = a
    ob.hide_render = True
    return ob


def clean(ob):
    """No empty faces, four weights at most, and they add up to one."""
    me = ob.data; bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-5, edges=bm.edges[:])
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_area() < 1e-9], context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bm.to_mesh(me); bm.free(); me.validate(clean_customdata=False)
    for v in me.vertices:
        g = sorted(((a.weight, a.group) for a in v.groups), reverse=True); t = sum(w for w, _ in g[:4]) or 1
        for w, i in g[4:]: ob.vertex_groups[i].remove([v.index])
        for w, i in g[:4]: ob.vertex_groups[i].add([v.index], w / t, 'REPLACE')
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=radians(58))


def mix(A, B, t, lift=0.):
    """Between two placements: turn the short way, move in an arc."""
    a, q, _ = A.decompose(); b, r, _ = B.decompose()
    if q.dot(r) < 0: r.negate()
    return Matrix.Translation(a.lerp(b, t) + Z * lift * 4 * t * (1 - t)) @ q.slerp(r, t).to_matrix().to_4x4()


def save(name, exported):
    """The .blend with all versions, and three .glb files, which stay out of Git."""
    s = bpy.context.scene; s.frame_start, s.frame_end = 1, 48; s.frame_set(1); studio()
    for a in D.actions: a.use_fake_user = True
    for m in list(D.materials):
        if not m.users: D.materials.remove(m)
    bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.file.pack_all()
    t = {'__name__': 'tidy', '__file__': 'x'}
    exec(open(os.path.join(ART, 'super-weapons', 'source', 'tidy.py'), encoding='utf8').read(), t)
    t['tidy_save'](os.path.join(HOME, name + '.blend'))
    for o in D.objects:
        if o.animation_data:
            for k in o.animation_data.nla_tracks: k.mute = False
    s.frame_set(1); bpy.context.view_layer.update()
    for suffix, keep in exported.items():
        for o in D.objects: o.select_set(False)
        for o in keep:
            o.select_set(True)
            while o.parent: o = o.parent; o.select_set(True)
        bpy.ops.export_scene.gltf(filepath=os.path.join(HOME, name + suffix + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_apply=False, export_optimize_animation_size=False, export_optimize_animation_keep_anim_object=True, export_optimize_animation_keep_anim_armature=True, export_extras=True, export_image_format='AUTO')
    print('OUT saved', name, flush=True)
