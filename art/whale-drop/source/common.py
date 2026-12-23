"""Shared setup. The modelling kit, painter, baker and clip helper are the ones the bosses were made with."""
import sys, os, ctypes, warnings; warnings.filterwarnings("ignore", category=DeprecationWarning)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT_ = os.path.dirname(HERE); ART_ = os.path.dirname(ROOT_)
sys.path[:0] = [HERE, os.path.join(ART_, 'bosses', 'source')]
if os.name == 'nt': ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40)     # idle: the game build comes first
import kit
from kit import *
kit.ROOT = ROOT = ROOT_; kit.MAPS = MAPS = os.path.join(HERE, 'maps'); WORK = os.path.join(ROOT, 'work'); os.makedirs(WORK, exist_ok=True)
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
D = bpy.data


def put(o, w):
    """w is a bone name, or a dict of bone -> weight array."""
    if isinstance(w, str): w = {w: np.ones(len(o.data.vertices))}
    for b, a in w.items():
        g = o.vertex_groups.new(name=b)
        for i in np.nonzero(a > .004)[0]: g.add([int(i)], float(a[i]), 'REPLACE')
    return o


def coords(o):
    c = np.empty(len(o.data.vertices) * 3, F); o.data.vertices.foreach_get('co', c); return c.reshape(-1, 3)


def st(a, lo, hi):
    t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)


def four(W):
    """Keep the four strongest weights per vertex and normalise."""
    names = list(W); A = np.stack([W[n] for n in names], 1)
    if A.shape[1] > 4: A = np.where(A < np.sort(A, 1)[:, -4][:, None], 0, A)
    A = np.where(A < .004, 0, A); A /= A.sum(1, keepdims=True); return {n: A[:, i] for i, n in enumerate(names)}


def bakeable(m):
    """Give an ordinary Principled material the outputs that bake_atlas looks for."""
    nt = m.node_tree
    if nt.nodes.get('BAKE_COLOR'): return m
    p = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new
    e = nt.nodes.new('ShaderNodeEmission'); e.name = 'BAKE_COLOR'; s = p.inputs['Base Color']
    if s.is_linked: L(s.links[0].from_socket, e.inputs[0])
    else: e.inputs[0].default_value = s.default_value
    c = nt.nodes.new('ShaderNodeCombineColor'); c.inputs[0].default_value = 1; r, q = p.inputs['Roughness'], p.inputs['Metallic']
    for a, b in ((r, 1), (q, 2)):
        if a.is_linked: L(a.links[0].from_socket, c.inputs[b])
        else: c.inputs[b].default_value = a.default_value
    e = nt.nodes.new('ShaderNodeEmission'); e.name = 'BAKE_ORM'; L(c.outputs[0], e.inputs[0]); p.name = 'BAKE_SHADE'; return m


def rig(name, bones, obs):
    """bones: name -> (head, tail, parent)."""
    d = D.armatures.new(name); a = D.objects.new(name, d); bpy.context.scene.collection.objects.link(a)
    for o in bpy.context.view_layer.objects: o.select_set(False)
    bpy.context.view_layer.objects.active = a; a.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, q, par) in bones.items(): b = d.edit_bones.new(n); b.head = V(p); b.tail = V(q); b.roll = 0
    for n, (p, q, par) in bones.items():
        if par: d.edit_bones[n].parent = d.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT'); a.select_set(False); d.display_type = 'STICK'
    for o in obs: m = o.modifiers.new('Rig', 'ARMATURE'); m.object = a; o.parent = a
    return a


def world_clip(arm, bones, name, frames, loop, pose, scaled=()):
    """pose(f) returns {bone: world 4x4 delta from rest}. A bone that is left out follows its parent."""
    import anim
    anim.name_scaled = lambda n: n in scaled
    def setter(f):
        w = pose(f); r = {}
        for n, (h, t, par) in bones.items():
            if n not in w: w[n] = w[par].copy() if par else Matrix()
            L = (w[par].inverted() if par else Matrix()) @ w[n]; h = V(h); sc = L.to_scale(); r[n] = (L @ h - h, L.to_quaternion().to_matrix(), sc.x)
        return r
    return anim.clip(arm, name, frames, loop, setter)


def about(p, R=None, off=(0, 0, 0), sc=1):
    p = V(p); return Matrix.Translation(p + V(off)) @ (R.to_4x4() if R is not None else Matrix()) @ Matrix.Scale(sc, 4) @ Matrix.Translation(-p)


def export(path, obs, anims=True):
    for o in D.objects: o.select_set(False)
    for o in obs: o.hide_set(False); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_animations=anims, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_skins=True, export_extras=True,
                              export_rest_position_armature=True, export_yup=True, export_image_format='AUTO')
    for o in obs: o.select_set(False)
