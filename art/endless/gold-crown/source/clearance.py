"""Which parts of a tower reach into the crown, at rest and while they move: python clearance.py [tower ...]

Turning parts are tried all the way round, nodding heads at their limits. Counts the faces that cross, and says how deep the crown's gold goes into the part.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for name in ('kit', 'crown', 'places', 'towers'):
    __file__ = os.path.join(HERE, name + '.py')
    exec(open(__file__, encoding='utf8').read())
from mathutils.bvhtree import BVHTree

# what turns by itself: part, axis, degrees to try. Parts that carry the crown turn with it
TURN = {
    'cannon': [('P6_Gimbal', 'X', 360), ('P6_Core', 'Y', 360)],
    'freezer': [('B6_IceAge_Globe', 'Z', 360), ('B6_Moons_Orbit', 'Z', 360), ('E6_AbsoluteZero_Spin', 'Y', 360)],
    'fan': [('GF_H6_Hurricane', 'Z', 360), ('GF_H6_Debris', 'Z', 360), ('GF_T6_Carousel', 'Z', 360), ('GF_H5_Tornado_L', 'Z', 360), ('GF_H5_Tornado_R', 'Z', 360)],
    'lightning': [('S6_Ring_A', 'X', 360), ('S6_Ring_B', 'Y', 360), ('S6_Core', 'X', 360), ('S6_Storm', 'Z', 360), ('O6_Cells', 'Z', 360)],
    'decoy': [('A1_Lamp_L', 'Z', 0)],
    'ramp': [('KK_Head', 'Z', 40), ('KK_Ear_L', 'ear', 50), ('KK_Ear_R', 'ear', 50)],
    'lighthouse': [('S6_SmallEye', 'Z', 360), ('L6_Ring_A', 'Z', 360), ('L6_Ring_B', 'Z', 360), ('L6_Moons', 'Z', 360), ('GL_Pitch', 'X', 15)],
    'whirlpool': [('C6_Maelstrom', 'Z', 360), ('GU_Lid', 'X', 20)],
    'lifeguard': [('LP_Head', 'Z', 25), ('R6_Rotor', 'Z', 360)],
}


def tree(o, M=None):
    M = M or o.matrix_world
    return BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])


for key in sys.argv[1:] or TOWERS:
    begin(); collection('crown')
    pieces = build()
    obs = load(key)
    ears = json.load(open(ART + '/ramp-tower/parts.json'))['ear_axis'] if key == 'ramp' else {}
    for a, b_ in ((6, 2), (2, 6)):
        seen = [o for o in dress(key, obs, a, b_) if '_FX_' not in o.name]
        par, p, t, k, on = PLACES[key, a, b_]
        local = obs[par].matrix_world.inverted() @ T(p, t, k)
        hits = {}

        def test(pose):
            bpy.context.view_layer.update()
            W = obs[par].matrix_world @ local
            mine = {n[3:]: tree(o, W @ Matrix.Translation(o.location)) for n, o in pieces.items() if shows(n, on)}
            for o in seen:
                q = tree(o)
                for n, m in mine.items():
                    c = len(m.overlap(q))
                    if c > hits.get((o.name, n), (0, ''))[0]: hits[o.name, n] = (c, pose)
        test('rest')
        for part, axis, far in TURN[key]:
            o = obs[part]
            keep = o.matrix_basis.copy()
            steps = [360 * i / 24 for i in range(1, 24)] if far == 360 else [-far, -far / 2, far / 2, far]
            for deg in steps:
                v = {'X': X, 'Y': Y, 'Z': Z}.get(axis) or V(ears[part])
                o.matrix_basis = keep @ Matrix.Rotation(radians(deg), 4, v)
                test('%s %+.0f' % (part, deg))
            o.matrix_basis = keep
        print('OUT', key, a, b_, '; '.join('%s x %s: %d (%s)' % (n, m, c, w) for (n, m), (c, w) in sorted(hits.items(), key=lambda h: -h[1][0])) or 'nothing', flush=True)
