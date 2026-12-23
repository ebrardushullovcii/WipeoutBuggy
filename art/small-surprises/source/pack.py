"""Shared by all six small surprises: the finds' modelling kit, moving parts as bones, lighter versions, simple collision, one file for each surprise.

A piece is something the game places on its own. Its parts are rigid, every part is one bone, and all bones hang directly on `root`. A piece without clips has no skeleton."""
import os, sys, time; os.environ.setdefault('QUIET', '1'); sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); ART_ = os.path.dirname(HOME)
sys.path[:0] = [HERE, os.path.join(ART_, 'finds', 'source')]
import bpy, bmesh
sys.path.append(os.path.join(sys.prefix, 'lib', 'python%d.%d' % sys.version_info[:2], 'site-packages', 'bpy', '5.3', 'python', 'lib', 'python3.13', 'site-packages'))      # openvdb, when Blender runs as a Python module
from base import *
import kit
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = kit.ROOT = os.path.dirname(HERE); kit.MAPS = os.path.join(HERE, 'maps'); WORK = os.path.join(HOME, 'work'); os.makedirs(WORK, exist_ok=True)
COL.update(plastic=('#fff3da', .4, 0, dict(wear=.1)), paper=('#c89a5e', .85, 0, dict(wear=.1, grain=.8, bump=.2, bump_scale=6)), bread=('#e9b872', .85, 0, dict(wear=0, grain=.8, bump=.2, bump_scale=14)), crust=('#a8622a', .8, 0, dict(wear=0, grain=.6)), salad=('#6fbf3a', .5, 0, dict(wear=0)), cheese=('#ffc935', .4, 0, dict(wear=0)), ham=('#ff8f98', .5, 0, dict(wear=0)), tomato=('#ef3b2c', .3, 0, dict(wear=0)),
           hay=('#d9a14e', .9, 0, dict(grain=1)), twig=('#8a5a32', .85, 0, dict(grain=1, wear=.3)), twigd=('#5f3b22', .9, 0, dict(grain=1)), brass=('#ffb630', .2, .75, dict(wear=.2, grain=.3)), brassd=('#c97a14', .3, .7, {}), weed=('#5f9a34', .7, 0, dict(grain=.7)), weedd=('#3f7030', .75, 0, dict(grain=.7)),
           enamel=('#bfe6e2', .25, 0, dict(wear=.25)), enamell=('#dff6f2', .25, 0, dict(wear=.2)), piano=('#8a4a33', .3, 0, dict(grain=.8, wear=.4)), sofa=('#d9436f', .85, 0, dict(grain=.6)), sofal=('#ff8ab0', .85, 0, dict(grain=.6)), booth=('#e02d2a', .3, 0, dict(wear=.4)), glass=('#8fd8e6', .08, 0, dict(wear=0, grain=.2)), rubber=('#2fa8b0', .3, 0, dict(wear=.3)), trunk=('#a5714a', .85, 0, dict(grain=1)), leaf=('#43b04a', .5, 0, dict(grain=.5)), leafd=('#2f8a45', .55, 0, dict(grain=.5)), lake=('#35c3e8', .05, 0, dict(wear=0, grain=.5, ao=.1)), laked=('#1f9fdc', .05, 0, dict(wear=0, grain=.5, ao=.1)), lakel=('#8ff0f2', .05, 0, dict(wear=0, grain=.4, ao=.1)), coco=('#6b4226', .8, 0, {}), black=('#23252d', .45, 0, dict(wear=.2)))


class Piece:
    """parts: {name: (objects, turning point)}. With clips every part becomes a bone. clips: [(name, frames, fn, loop)], fn(frame from 0) -> {part: dict(t=, r=, s=)}. tris: how light the middle and the far version should be. rig: a skeleton that's already there, then the parts are named after its bones. whole: parts that keep all their faces. shift: moves the finished piece, when its origin isn't where it was built. col: [Mesh or object], simple and solid."""
    def __init__(s, name, parts, clips=(), tris=(.36, .11), col=(), keep=(), shift=(0, 0, 0), rig=None, whole=()): s.rig = rig; s.whole = whole; s.name, s.clips, s.tris, s.col, s.keep, s.shift = name, list(clips), tris, list(col), keep, Matrix.Translation(V(shift)); s.parts = {n: (o if isinstance(o, list) else [o], V(p)) for n, (o, p) in parts.items()}
def built(o, name='part'): return o.build(name) if isinstance(o, kit.Mesh) else o


def thin(o, k):
    if o.data.has_custom_normals: bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = k; d.use_collapse_triangulate = True; bake_mods(o)
def unique(o):
    """Heavy thinning can fold a flat piece onto itself. One of the two faces goes, as every importer would drop it anyway."""
    m = bmesh.new(); m.from_mesh(o.data); seen = set(); twice = []
    for f in m.faces:
        k = frozenset(tuple(round(c, 5) for c in v.co) for v in f.verts); twice.append(f) if len(k) < 3 or k in seen else seen.add(k)
    if twice: bmesh.ops.delete(m, geom=twice, context='FACES'); m.to_mesh(o.data)
    m.free(); return o
def small(o, r):
    """Drops loose bits smaller than r metres."""
    m = bmesh.new(); m.from_mesh(o.data); seen = set(); drop = []
    for v0 in m.verts:
        if v0 in seen: continue
        isl, st = [], [v0]; seen.add(v0)
        while st:
            v = st.pop(); isl.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen: seen.add(w); st.append(w)
        if max(max(c) - min(c) for c in zip(*(v.co for v in isl))) < r: drop += isl
    if drop and len(drop) < len(m.verts): bmesh.ops.delete(m, geom=drop, context='VERTS'); m.to_mesh(o.data)
    m.free()


def skeleton(name, bones, at=None):
    d = bpy.data.armatures.new(name + '_Rig'); a = bpy.data.objects.new(name, d); bpy.context.scene.collection.objects.link(a); bpy.context.view_layer.objects.active = a; bpy.ops.object.mode_set(mode='EDIT')
    for b, p in bones.items():
        e = d.edit_bones.new(b); e.head = p; e.tail = V(p) + Y * .12; e.roll = 0
        if b != 'root': e.parent = d.edit_bones['root']
    bpy.ops.object.mode_set(mode='OBJECT'); d.display_type = 'STICK'
    for b in a.pose.bones: b.rotation_mode = 'QUATERNION'
    a.animation_data_create(); return a
def quat(r): return Euler([radians(x) for x in r]).to_quaternion() if isinstance(r, (tuple, list)) else r.to_quaternion() if isinstance(r, Matrix) else r
def animate(arm, name, frames, fn, loop, tag=''):
    """One key a frame. Frame 1 is the first, a loop ends on a copy of it. Bones point along Y without a roll, so their axes are the world's."""
    act = bpy.data.actions.new(name + tag); arm.animation_data.action = act; keys = {b.name: [] for b in arm.pose.bones}; last = {}
    for i in range(frames + 1):
        q = fn(0 if loop and i == frames else i)
        for b in keys:
            v = q.get(b, {}); r = quat(v.get('r', (0, 0, 0))); z = v.get('s', 1); z = tuple(z) if isinstance(z, (tuple, list)) else (z,) * 3
            if b in last and last[b].dot(r) < 0: r = -r
            last[b] = r.copy(); keys[b].append((*v.get('t', (0, 0, 0)), *r, *[max(.001, a) for a in z]))
    for b in keys:
        for path in ('location', 'rotation_quaternion', 'scale'): arm.pose.bones[b].keyframe_insert(path, frame=1, group=b)
    cv = {(q.data_path, q.array_index): q for l in act.layers for s in l.strips for cb in s.channelbags for q in cb.fcurves}
    for b, k in keys.items():
        k = np.array(k, F)
        for path, o, w in (('location', 0, 3), ('rotation_quaternion', 3, 4), ('scale', 7, 3)):
            for j in range(w): c = cv['pose.bones["%s"].%s' % (b, path), j]; v = k[:, o + j]; x = np.arange(1, len(v) + 1, dtype=F); c.keyframe_points.add(len(v) - 1); c.keyframe_points.foreach_set('co', np.stack([x, v], 1).ravel()); c.keyframe_points.foreach_set('interpolation', [1] * len(v)); c.update()
    act.use_frame_range = True; act.frame_start, act.frame_end = 1, frames + 1; act.use_cyclic = loop; act.use_fake_user = True; arm.animation_data.action = None; t = arm.animation_data.nla_tracks.new(); t.name = name; t.strips.new(name, 1, act); t.mute = True
    for b in arm.pose.bones: b.matrix_basis = Matrix.Identity(4)


def start(): s = reset(); forget(); LABELS.clear(); s.render.fps = FPS; return s
def pack(file, pieces, px=2048, look=None):
    """Paints everything of one surprise into one set of pictures, makes the lighter versions, the skeletons and the clips, and saves ../<file>/<file>.blend. look(material): last touches, like see-through."""
    t0 = time.time(); s = bpy.context.scene; path = file; file = file.split('/')[-1]; every = [o for p in pieces for obs, _ in p.parts.values() for o in obs]; bake_atlas(file, list({o.name: o for o in every}.values()), px, 12); title = 'M_' + ''.join(w.capitalize() for w in file.split('-')); mat = next(m for m in bpy.data.materials if m.name == file + ' | atlas'); mat.name = title; mat.use_backface_culling = False; look and look(mat)
    for o in [o for o in bpy.data.objects if o.name.startswith('PROJ_')]: bpy.data.objects.remove(o)
    solid_ = bpy.data.collections.new('collision'); s.collection.children.link(solid_)
    for p in pieces:
        col = bpy.data.collections.new('piece ' + p.name); s.collection.children.link(col); arm = skeleton(p.name, {'root': (0, 0, 0), **{n: at for n, (_, at) in p.parts.items()}}) if p.clips and not p.rig else p.rig; made = [arm] if arm else []; count = []; full = sum(tri_count(o) for obs, _ in p.parts.values() for o in obs)
        for lod in (0, 1, 2):
            new = []; k = p.tris[lod - 1] if lod else 1; k = k / full if k > 1 else k
            for n, (obs, _) in p.parts.items():
                for o in obs:
                    q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); new.append(q); q.data.uv_layers[0].name = 'UVMap'
                    while q.data.color_attributes: q.data.color_attributes.remove(q.data.color_attributes[0])
                    if lod == 2 and n not in p.keep: small(q, .035 * max(q.dimensions))
                    if lod and n not in p.whole and tri_count(q) * k > 6: thin(q, min(1, k * full / max(1, full)))
                    lod and unique(q)
                    if arm: q.vertex_groups.clear(); q.vertex_groups.new(name=n).add(range(len(q.data.vertices)), 1, 'REPLACE')
            o = join('%s_LOD%d' % (p.name, lod), new); count.append(tri_count(o)); o.hide_render = lod > 0; made.append(o)
            o.data.transform(p.shift)
            if arm: o.parent = arm; o.modifiers.new('Rig', 'ARMATURE').object = arm
        for c in [] if p.rig else p.clips: animate(arm, *c, tag='' if len(pieces) == 1 or sum(any(c[0] == d[0] for d in q.clips) for q in pieces) == 1 else ' | ' + p.name)
        for i, c in enumerate(p.col):
            c = built(c, 'col'); c.data.transform(p.shift); c.name = c.data.name = p.name + '_Col' + ('_%d' % (i + 1) if len(p.col) > 1 else ''); c.data.materials.clear(); c.hide_render = True; c.display_type = 'WIRE'
            for q in list(c.users_collection): q.objects.unlink(c)
            solid_.objects.link(c)
        for o in made:
            for q in list(o.users_collection): q.objects.unlink(o)
            col.objects.link(o)
        co = np.array([v.co for v in made[-3].data.vertices]); print('RESULT', file, p.name, 'triangles', count, 'from', co.min(0).round(2), 'to', co.max(0).round(2), 'clips', [(c[0], c[1] + 1) for c in p.clips], flush=True)
    for o in every:
        try: bpy.data.objects.remove(o)
        except ReferenceError: pass
    save(path, t0)
def save(file, t0):
    s = bpy.context.scene
    for o in bpy.data.objects:
        if '_LOD1' in o.name or '_LOD2' in o.name: o.hide_set(True)
    bpy.data.orphans_purge(do_recursive=True)
    for im in bpy.data.images:
        if im.packed_file: im.filepath_raw = '//' + im.name.split('.')[0] + '.png'; [setattr(q, 'filepath', im.filepath_raw) for q in im.packed_files]
    s.frame_start, s.frame_end = 1, 60; s.frame_set(1); bpy.context.preferences.filepaths.save_version = 0; folder, file = (file.split('/') * 2)[:2] if '/' in file else (file, file); os.makedirs(os.path.join(HOME, folder), exist_ok=True); f = os.path.join(HOME, folder, file + '.blend'); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True); print('RESULT saved', file, round(os.path.getsize(f) / 1e6, 1), 'MB', round(time.time() - t0), 's', flush=True)
def hull(pts):
    """The smallest solid shape without dents around some points."""
    m = bmesh.new(); [m.verts.new(p) for p in pts]; h = bmesh.ops.convex_hull(m, input=m.verts); bmesh.ops.delete(m, geom=[g for g in h['geom_interior'] + h['geom_unused'] if isinstance(g, bmesh.types.BMVert)], context='VERTS'); bmesh.ops.recalc_face_normals(m, faces=m.faces); me = bpy.data.meshes.new('col'); m.to_mesh(me); m.free(); o = bpy.data.objects.new('col', me); bpy.context.scene.collection.objects.link(o); return o
def block(c, h, r=(0, 0, 0)):
    R_ = Euler([radians(a) for a in r]).to_matrix(); return hull([V(c) + R_ @ V((x * h[0], y * h[1], z * h[2])) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)])
def drum(c, r, h, n=10): return hull([V(c) + V((r * cos(tau * i / n), r * sin(tau * i / n), z * h)) for i in range(n) for z in (-1, 1)])
