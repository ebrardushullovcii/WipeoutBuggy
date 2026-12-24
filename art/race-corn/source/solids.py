"""What a racing car can touch, by the same rules as the game's race export, for the test car in map-coast/source/roam.py.

  python source/solids.py        after build.py. Writes work/collision-race.npz and work/marks.json"""
import json, os, re
import bpy, numpy as np
bpy.ops.wm.open_mainfile(filepath=os.path.abspath('race-corn.blend')); s = bpy.context.scene; T = []; I = []; N = []; seen = {}


def coords(me): co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); return co.reshape(-1, 3)
def tris(me): me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', t); return t.reshape(-1, 3)


for c in s.collection.children:
    for o in c.all_objects:
        if o.type != 'MESH' or c.name[:2] not in ('02', '07', '09'): continue
        n = o.data.name
        if c.name[:2] == '07' and not n.lower().startswith('breakaway'): continue
        if n not in seen: seen[n] = coords(o.data)[tris(o.data)]
        M = np.array(o.matrix_world); t = seen[n] @ M[:3, :3].T + M[:3, 3]; T.append(t.astype('f4')); I.append(np.full(len(t), len(N), 'i4')); N.append(n)
g = coords(s.objects['Headlands • ground'].data); gx, gy = np.unique(g[:, 0].round(3)), np.unique(g[:, 1].round(3)); H = g[:, 2].reshape(len(gy), len(gx))
json.dump({o.name: [list(map(float, o.matrix_world.translation)), float(o.matrix_world.to_euler().z)] for c in s.collection.children if c.name[:2] == '10' for o in c.objects}, open('work/marks.json', 'w'))
np.savez('work/collision-race.npz', tri=np.vstack(T), id=np.concatenate(I), names=np.array(N), gx=gx, gy=gy, H=H, water=-50.); print('solid pieces', len(N), 'triangles', sum(map(len, T)), 'ground', H.shape, sorted(set(N)))
