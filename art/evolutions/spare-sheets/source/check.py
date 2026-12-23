"""Like ../../day-out/source/check.py, and it puts all six surfers under the sheet in every frame: python check.py"""
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/start.py', encoding='utf8').read())
FILE, LOOPS = 'spare-sheets', ('Spare_Run', 'Ironing_Loop')


def EXTRA(go):
    """Does any part of a surfer stick out of his sheet? Above the knees nothing may."""
    from mathutils.bvhtree import BVHTree
    sheet = bpy.data.objects['SpareSheet']
    arm, ms = surfer(LOOKS, 1)
    for clip_, first in (('Spare_Run', 1), ('Spare_Boo', 1), ('Spare_Catch', 12)):
        worst = {}
        for f in range(first, CLIPS[clip_][0] + 1):
            go(clip_, f)
            m = frozen(sheet)
            tree = BVHTree.FromPolygons([v.co for v in m.vertices], [p.vertices[:] for p in m.polygons])
            put_pose(arm, clip_, f)
            for o in ms:
                look, out = o.name.split('-')[1].split('_')[0], 0
                for p in frozen_points([o]):
                    if p[2] < .62: continue
                    if tree.ray_cast(V(p), Z)[0]: continue          # there is cloth above it
                    d = tree.find_nearest(V(p))[3]
                    if d > out: out, where = d, [round(float(x), 2) for x in p]
                if out > worst.get(look, (0,))[0]: worst[look] = (round(out, 3), f, where)
            bpy.data.meshes.remove(m)
        print('OUT sticks out', clip_, worst, flush=True)
        for look, w in worst.items(): need(w[0] < .012, 'sticks out %s %s %s' % (clip_, look, w))


exec(open(os.path.join(HOME, '..', 'day-out', 'source', 'check.py'), encoding='utf8').read())
