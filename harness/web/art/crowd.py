"""The surfers for the page: six looks in all frames of a few moves, as positions and normals the graphics card reads by itself. python crowd.py <surfer-crowd.blend> <out folder>"""
import bpy, json, sys, os
import numpy as np
src, out = sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src)); os.makedirs(out, exist_ok=True)
rig = bpy.data.objects['surfer-crowd']; scene = bpy.context.scene
MOVES = dict(Run=range(1, 19, 2), Attack=range(1, 46, 5), Ride=range(1, 43, 7), Wipeout_A=range(1, 38, 5), GetUp=range(1, 19, 4), Cheer=range(1, 37, 6))
moves, at = {}, 0
for m, r in MOVES.items(): moves[m] = [at, len(r)]; at += len(r)
looks, blob = [], b''
for who in ('bo', 'coco', 'finn', 'june', 'kip', 'luna'):
    o = bpy.data.objects[f'surfer-{who}_LOD2']; rows, uv = [], None
    for m, r in MOVES.items():
        a = bpy.data.actions[m]; rig.animation_data_create(); rig.animation_data.action = a
        if hasattr(rig.animation_data, 'action_slot') and a.slots: rig.animation_data.action_slot = a.slots[0]
        for f in r:
            scene.frame_set(f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = e.to_mesh(); me.calc_loop_triangles()
            L = np.array([l for t in me.loop_triangles for l in t.loops]); V = np.array([me.loops[int(l)].vertex_index for l in L])
            P = np.array([v.co for v in me.vertices]); M = np.array(o.matrix_world); P = P @ M[:3, :3].T + M[:3, 3]
            N = np.array([me.loops[int(l)].normal for l in L]) @ M[:3, :3].T; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6)
            if uv is None: U = me.uv_layers[0].data; uv = np.array([U[int(l)].uv for l in L], 'f4'); count = len(L)
            assert len(L) == count
            rows.append((P[V].astype('f4'), N.astype('f4'))); e.to_mesh_clear()
    looks.append(dict(name=who, corners=count, at=len(blob)))
    blob += uv.tobytes() + b''.join(np.clip(p * 6000, -32767, 32767).astype('i2').tobytes() for p, _ in rows) + b''.join((n * 127).astype('i1').tobytes() for _, n in rows)
    blob += b'\0' * (-len(blob) % 4)
json.dump(dict(looks=looks, moves=moves, frames=at, scale=1 / 6000), open(os.path.join(out, 'crowd.json'), 'w')); open(os.path.join(out, 'crowd.bin'), 'wb').write(blob)
img = bpy.data.images['surfer-crowd-color.png']; img.scale(1024, 1024); img.filepath_raw = os.path.abspath(os.path.join(out, 'crowd.jpg')); img.file_format = 'JPEG'; img.save()
print(looks, moves, len(blob))
