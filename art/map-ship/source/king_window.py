"""King Kelvin from the chest up, for the kitchen window: the finished king from art/bosses in his cheering pose, his picture baked into
vertex colours and thinned out. python source/king_window.py   writes source/king-window.npz, so that nobody needs his big file afterwards."""
import sys
from pathlib import Path
import bpy, bmesh, numpy as np
HERE = Path(__file__).resolve().parent; KEEP = 9000                       # triangles
bpy.ops.wm.open_mainfile(filepath=str((HERE / '..' / '..' / 'bosses' / 'surfer-king' / 'surfer-king.blend').resolve())); data = bpy.data; s = bpy.context.scene; rig = data.objects['KK_Rig']
frame = int(sys.argv[1]) if len(sys.argv) > 1 else 13; act = data.actions['Cheer']; rig.animation_data_create(); rig.animation_data.action = act
for t in rig.animation_data.nla_tracks: t.mute = True
if getattr(act, 'slots', None): rig.animation_data.action_slot = act.slots[0]
s.frame_set(frame); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); pictures = {}
def picture(m):
    n = next(i.image for i in m.node_tree.nodes if i.type == 'TEX_IMAGE' and i.image and 'color' in i.image.name)
    if n.name not in pictures: a = np.empty(n.size[0] * n.size[1] * 4, 'f'); n.pixels.foreach_get(a); pictures[n.name] = a.reshape(n.size[1], n.size[0], 4)[..., :3]
    return pictures[n.name]
bm = bmesh.new(); tint = bm.verts.layers.float_color.new('Dye')
head = rig.matrix_world @ rig.pose.bones['head'].head
for o in data.objects:
    if o.type != 'MESH' or not o.name.startswith('KK_') or '0' not in o.name.split('_')[1] or any(w in o.name for w in ('Foam', 'Wave', 'Trunks', 'Dizzy', 'Board', 'Seaweed', 'Puddle', 'Plug')): continue
    e = o.evaluated_get(dg); m = e.to_mesh(); M = o.matrix_world; uv = m.uv_layers[0].data; img = picture(m.materials[0]); h, w = img.shape[:2]; V = [M @ v.co for v in m.vertices]; made = {}
    for p in m.polygons:
        c = sum((V[i] for i in p.vertices), V[0] * 0) / len(p.vertices)
        if c.z < head.z - 1.6 or c.y > head.y + 1.1: continue             # below his chest, or behind the wall
        f = []
        for l in p.loop_indices:
            i = m.loops[l].vertex_index
            if i not in made: v = made[i] = bm.verts.new(V[i] - head); q = uv[l].uv; v[tint] = (*img[int(q.y % 1 * (h - 1)), int(q.x % 1 * (w - 1))], 1)
            f.append(made[i])
        try: bm.faces.new(f)
        except ValueError: pass
    print(o.name, len(made)); e.to_mesh_clear()
me = data.meshes.new('king'); bm.to_mesh(me); o = data.objects.new('king', me); s.collection.objects.link(o); mod = o.modifiers.new('thin', 'DECIMATE'); n = sum(len(p.vertices) - 2 for p in me.polygons); mod.ratio = min(1, KEEP / n)
m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles(); v = np.empty(len(m.vertices) * 3, 'f'); m.vertices.foreach_get('co', v); c = np.empty(len(m.vertices) * 4, 'f'); m.color_attributes[0].data.foreach_get('color', c); t = np.empty(len(m.loop_triangles) * 3, 'i4'); m.loop_triangles.foreach_get('vertices', t)
v = v.reshape(-1, 3); np.savez_compressed(HERE / 'king-window.npz', v=v.astype('f2'), c=(np.clip(c.reshape(-1, 4)[:, :3], 0, 1) * 255).round().astype('u1'), t=t.reshape(-1, 3).astype('u2')); print('king', n, '->', len(t) // 3, v.min(0), v.max(0))
