"""Builds every part of the tower into P. Other scripts run this first. python build.py lists the triangles."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
exec(open(HERE + '/kit.py', encoding='utf8').read())
sys.path.insert(0, HERE)                                                             # the kit puts its own folder first
import tiers                                                                         # noqa: E402

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = 'METRIC'
materials()
start()
for piece in os.getenv('ONLY', 'norbert scenic rush').split():
    if os.path.exists('%s/%s.py' % (HERE, piece)): exec(compile(open('%s/%s.py' % (HERE, piece), encoding='utf8').read(), piece + '.py', 'exec'))
bpy.context.view_layer.update()

if __name__ == '__main__' and os.path.basename(sys.argv[0]) == 'build.py':
    for n, o in sorted(P.items(), key=lambda q: -tris(q[1])): print('%-22s %6d' % (n, tris(o)))
    named = {n for n, _ in tiers.PARTS} | set(tiers.LOOSE)
    print('not in the table', set(P) - named, 'missing', named - set(P))
    count = {m: sum(tris(P[n]) for n in tiers.visible(*m) if n in P) for m in tiers.MIXES}
    print({k: count[k] for k in ((0, 0), (3, 0), (4, 0), (5, 0), (6, 0), (0, 3), (0, 4), (0, 5), (0, 6), (6, 2), (2, 6))}, 'heaviest', max(count.items(), key=lambda q: q[1]))
