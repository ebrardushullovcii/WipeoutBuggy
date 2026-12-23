"""Builds the geese. blender -b -P make.py -- desert | dam      one baked picture, four meshes and the coast's own skeleton with its clips, in ../car-hunter-<place>.blend
blender -b -P make.py -- coast      only the lightest mesh, for the finished goose in ../../more-enemies. It uses that goose's own picture and goes to ../car-hunter-coast-lod3.blend
Bake and save happen in one run, so picture and layout always belong together. Python packages: NumPy."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import base
from kit import *
import geese
place = sys.argv[sys.argv.index('--') + 1]; T0 = time.time(); S = reset(); base.pictures(); n = base.NAME; old = os.path.join(base.COAST, n + '.blend'); LIMIT = (7290, 3600, 1000, 364)
def grab(names):
    with bpy.data.libraries.load(old) as (x, y): y.objects = names
    return list(y.objects)


def colours(near, im):
    """Every face of the full mesh: middle, material, the colour the picture has there, and its place in the picture."""
    w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)[..., :3]; me = near.data; U = me.uv_layers['UV'].data; out = {}
    for p in me.polygons:
        uv = np.array([tuple(U[l].uv) for l in p.loop_indices]); m = uv.mean(0); area = .5 * abs(sum(uv[i - 1][0] * uv[i][1] - uv[i][0] * uv[i - 1][1] for i in range(len(uv)))) * w * h; q = [m * (1 - k) + c * k for k in (0, .5) for c in uv]; col = np.mean([px[min(h - 1, int(b * h)), min(w - 1, int(a * w))] for a, b in q], 0); out.setdefault(NAMES[p.index], []).append((np.array(p.center), col, area, uv, m, np.array(p.normal)))
    return out


def dress(ob, near, im):
    """The lightest mesh gets no picture of its own. Each of its faces borrows a spot of the right colour from the big picture: from a near face of the same material, the most typical of them."""
    C = colours(near, im); me = ob.data; me.uv_layers.remove(me.uv_layers['Art']); U = me.uv_layers['UV'].data
    for p in me.polygons:
        c = np.array(p.center); L = C[me.materials[p.material_index].name.split('.')[0]]; L = sorted((q for q in L if q[2] > 6) if any(q[2] > 6 for q in L) else L, key=lambda q: np.linalg.norm(q[0] - c) - .10 * float(np.dot(q[5], np.array(p.normal))))[:14]; mid = np.median([q[1] for q in L], 0); b = min(L, key=lambda q: np.abs(q[1] - mid).sum() - .0004 * min(q[2], 300)); k = len(b[3])
        for i, l in enumerate(p.loop_indices): U[l].uv = b[4] + (b[3][i % k] - b[4]) * .45


if place == 'coast':
    near = grab([n + '_LOD0'])[0]; S.collection.objects.link(near); m = geese.near('coast'); d = max((near.matrix_world @ a.co - b).length for a, b in zip(near.data.vertices, m.v)); assert len(m.f) == len(near.data.polygons) and d < 1e-4, 'the coast goose has changed'
    NAMES = [m.mats[i].name for i in m.mi]; mat = near.data.materials[0]; im = next(q.image for q in mat.node_tree.nodes if q.type == 'TEX_IMAGE' and q.image.colorspace_settings.name == 'sRGB'); lods = []
else:
    m = base.hidden(geese.near(place)); near = m.build(n + '_LOD0', geese.BONES); NAMES = [m.mats[i].name for i in m.mi]; print('BOUNDS', [round(min(v.co[i] for v in near.data.vertices), 2) for i in range(3)], [round(max(v.co[i] for v in near.data.vertices), 2) for i in range(3)], 'TRIS', tri_count(near)); assert tri_count(near) <= LIMIT[0], tri_count(near)
    bake(near, '%s-%s' % (n, place), 2048, 24); mat = near.data.materials[0]; im = next(q.image for q in mat.node_tree.nodes if q.type == 'TEX_IMAGE' and q.image.colorspace_settings.name == 'sRGB'); lods = [near] + [simpler(near, '%s_LOD%d' % (n, i), LIMIT[i] / 1.02) for i in (1, 2)]
far = geese.light(place).build(n + '_LOD3', geese.BONES); dress(far, near, im); far.data.materials.clear(); far.data.materials.append(mat); far.data.polygons.foreach_set('material_index', [0] * len(far.data.polygons)); print('LOD', far.name, tri_count(far)); assert tri_count(far) <= LIMIT[3], tri_count(far); lods.append(far)
arm = near.parent or grab([n])[0]; S.collection.objects.link(arm); assert arm.name == n and {b.name for b in arm.data.bones} == set(geese.BONES)
if place == 'coast':      # the clips stay with the finished goose
    bpy.data.objects.remove(near); arm.animation_data_clear()
else:
    for t in arm.animation_data.nla_tracks: t.strips[0].action.use_fake_user = True
    use(arm, 'Run', 1); S.frame_end = int(arm.animation_data.nla_tracks['Run'].strips[0].frame_end) - 1
for o in lods: bind(o, arm)
S.render.fps = 30; S.frame_start = 1
for o in lods[1:]: o.hide_render = True; o.hide_set(True)
for o in [o for o in bpy.data.objects if o not in lods + [arm]]: bpy.data.objects.remove(o)
for q in list(bpy.data.materials):
    if q is not mat: bpy.data.materials.remove(q)
for a in [] if place != 'coast' else list(bpy.data.actions): bpy.data.actions.remove(a)
bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; there = '//source/maps/' if place != 'coast' else '//../more-enemies/source/maps/'
for i in bpy.data.images:
    if i.packed_file:
        i.filepath_raw = there + i.name + '.png'; [q.__setattr__('filepath', i.filepath_raw) for q in i.packed_files]
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(base.ROOT, n + ('-%s.blend' % place if place != 'coast' else '-coast-lod3.blend')), compress=True); print('DONE', place, round(time.time() - T0, 1), 's', flush=True)
