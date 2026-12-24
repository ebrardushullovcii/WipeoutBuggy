"""Read the ground of the two maps this race connects, and where their gates stand, so both ends of the track meet them.
python source/neighbours.py ../map-ski/map-ski.blend ../map-moon/map-moon.blend     writes data/neighbours.npz. Only needed after one of the maps has changed"""
import bpy, os, sys
import numpy as np
os.makedirs('data', exist_ok=True); out = {}
for key, file in zip(('ski', 'moon'), sys.argv[1:]):
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(file)); me = next(o for o in bpy.data.objects if o.type == 'MESH' and o.name.endswith('• ground')).data
    p = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', p); p = p.reshape(-1, 3); X = np.unique(p[:, 0].round(2)); Y = np.unique(p[:, 1].round(2)); z = p[np.lexsort((p[:, 0], p[:, 1].round(2))), 2].reshape(len(Y), len(X))
    out.update({key + '_z': z[::2, ::2].astype('f2'), key + '_x': X[::2].astype('f4'), key + '_y': Y[::2].astype('f4')})
    g = bpy.data.objects['RaceGate' if key == 'ski' else 'RaceArrival'].matrix_world.translation; out[key + '_gate'] = np.array(g[:], 'f4'); print(key, z.shape, 'gate', g[:])
np.savez_compressed('data/neighbours.npz', **out); print(os.path.getsize('data/neighbours.npz') // 1000, 'KB')
