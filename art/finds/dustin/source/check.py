"""Measures the finished clips in dustin.blend: python check.py
Loops close, clips fit onto each other, nothing sticks in the ground while he waits. Prints the size and how high the end of the hose is, which the game needs."""
from look import load, play
from dustin import *
from moves import CLIPS
O = load(); o = O['Dustin_LOD0']; END = {n: k + 1 for n, k, *_ in CLIPS}
def at(clip, f):
    play(O, clip, f); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3, F); m.vertices.foreach_get('co', a); e.to_mesh_clear(); return a.reshape(-1, 3)
g = {q.index: q.name for q in o.vertex_groups}; main = np.array([g[max(v.groups, key=lambda x: x.weight).group] for v in o.data.vertices])
for n, k, _, loop in CLIPS:
    if loop: d = np.abs(at(n, 1) - at(n, k + 1)).max(); assert d < 1e-4, (n, d); print('RESULT loop', n, 'closes to %.3f mm' % (d * 1000))
for a, b in (('Dustin_Idle', 'Dustin_Hop'), ('Dustin_Hop', 'Dustin_Suck_Loop'), ('Dustin_Suck_Loop', 'Dustin_Burp'), ('Dustin_Burp', 'Dustin_Fly')): d = np.abs(at(a, END[a]) - at(b, 1)).max(); print('RESULT', a, '->', b, '%.2f mm' % (d * 1000)); assert d < .002, (a, b, d)
low = min((float(at('Dustin_Idle', f)[main == m, 2].min()), m, f) for f in range(1, 62, 2) for m in ('nozzle', 'hose8', 'wheel.L', 'wheel.R', 'body')); print('RESULT lowest point while he waits %.3f m' % low[0], low[1:]); assert low[0] > -.02
a = at('Dustin_Idle', 1); print('RESULT size while he waits', np.round(np.ptp(a, 0), 2), 'body alone', np.round(np.ptp(a[~np.isin(main, ['nozzle'] + ['hose%d' % i for i in range(1, 9)] + ['cord1', 'cord2', 'cord3'])], 0), 2))
h = [at('Dustin_Suck_Loop', f)[main == 'nozzle'] for f in range(1, 25, 3)]; print('RESULT the end of the hose while he sucks: height', np.round([x[:, 2].max() for x in h], 2), 'in front', np.round([x[:, 1].mean() for x in h], 2))
print('RESULT weights a point', max(len([x for x in v.groups if x.weight > .001]) for v in o.data.vertices), 'bones', len(O['Dustin'].data.bones)); print('RESULT CHECK PASSED')
