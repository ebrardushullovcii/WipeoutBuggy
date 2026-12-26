"""Makes the game's meshes of the shark rider in her winter clothes, for Tools/build_clothes.py: python bake.py <ArtCache> <crowd.json>

Reads ../shark-rider.blend and dresses her with winter.py. Writes ArtCache/clothes/SharkRider: Shark0Ski to Shark3Ski, one for each damage step, with three versions each and one picture.
They move with the coast's picture of movements. crowd.json, the game's own, only says in which order the bones are."""
import json, os, shutil, sys
from pathlib import Path
import bpy, numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[2] / 'Game/Tools')]
import winter, bake_props as b

cache, about = sys.argv[1:3]; out = Path(cache) / 'clothes/SharkRider'; shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
order = json.load(open(about))['kinds']['SharkRider']['bones']
bpy.ops.wm.open_mainfile(filepath=str(HERE.parent / 'shark-rider.blend'), load_ui=False); winter.dress(); rig = bpy.data.objects['SR_Rig']
for i, c in enumerate(order): assert c in rig.data.bones, c
assert len(rig.data.bones) == len(order)
im = bpy.data.images['shark-rider_color']; a = np.empty(4096 * 4096 * 4, 'f'); im.pixels.foreach_get(a); a = (np.clip(a.reshape(4096, 4096, 4)[::-1, :, :3], 0, 1) * 255 + .5).astype('u1'); Image.fromarray(a).save(out / 'T_Shark0Ski_Base.png')


def part(o):
    """Points, normals, picture places and the three strongest bones of every corner, in glTF's axes like the rest of the crowd."""
    me = o.data; me.calc_loop_triangles(); n = len(me.vertices); co = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); M = np.array(o.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]
    li = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', li); nr = np.empty(len(me.loops) * 3, 'f'); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3) @ np.linalg.inv(M[:3, :3]); nr /= np.linalg.norm(nr, axis=1, keepdims=True)
    uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2).copy(); uv[:, 1] = 1 - uv[:, 1]; tri = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('loops', tri)
    J = np.zeros((n, 3), 'f'); W = np.zeros((n, 3), 'f'); names = [g.name for g in o.vertex_groups]
    for v in me.vertices:
        g = sorted(((g.weight, order.index(names[g.group])) for g in v.groups if g.weight > 1e-4 and names[g.group] in order), reverse=True)[:3]; s = sum(w for w, _ in g); assert s > 0, o.name
        for q in range(3): w, j = g[q] if q < len(g) else (0, g[0][1]); J[v.index, q], W[v.index, q] = j, w / s
    up = lambda p: np.stack([p[:, 0], p[:, 2], -p[:, 1]], 1); all_ = np.concatenate([up(co[li]), up(nr), uv, J[li], W[li]], 1).astype('f4'); keep, back = np.unique(all_, axis=0, return_inverse=True); return keep, back.ravel()[tri].reshape(-1, 3)


made = {}
for step in '0123':
    count = []
    for k in range(3):
        s = dict(at={}, tris=[], n=0)
        for o in sorted((o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('SR_S') and o.name.endswith(f'_LOD{k}') and step in o.name.split('_')[1]), key=lambda o: o.name):
            if o.name not in made: made[o.name] = part(o)
            v, t = made[o.name]
            for key, x in dict(POSITION=v[:, :3], NORMAL=v[:, 3:6], TEXCOORD_0=v[:, 6:8], TEXCOORD_1=v[:, 8:10], TEXCOORD_2=v[:, 11:13], TEXCOORD_3=np.stack([v[:, 10], v[:, 13]], 1)).items(): s['at'].setdefault(key, []).append(np.asarray(x, np.float32))
            s['tris'].append(t + s['n']); s['n'] += len(v)
        b.save(str(out / f'Shark{step}Ski_{k}.glb'), dict(Crowd=s)); count.append(sum(len(t) for t in s['tris']))
    print(f'Shark{step}Ski', count, 'triangles')
json.dump([dict(name=f'Shark{s}Ski', picture='Shark0Ski') for s in range(4)], open(out / 'wears.json', 'w'), indent=1)
