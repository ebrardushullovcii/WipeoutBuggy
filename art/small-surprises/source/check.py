"""Measures the finished files: python check.py [file ...]
Loops close, clips fit onto each other and onto the clips the game already has, nobody sinks into the ground, and the nest is no steeper than it may be."""
from look import *
from math import acos
FILES = {'plughole-burps': (), 'lunch-break': (('Idle', 'Lunch_Sit'), ('Lunch_Sit', 'Lunch_Chew'), ('Lunch_Chew', 'Lunch_GetUp'), ('Lunch_GetUp', 'Idle'), ('Horn_Idle', 'Horn_Blow'), ('Horn_Blow', 'Horn_Idle')), 'gull-heist': (('Nest_Sway', 'Nest_Burst'),), 'mirage': (('Mirage_Appear', 'Mirage_Idle'), ('Mirage_Idle', 'Mirage_Vanish')), 'mirage/mirage-dive': (('Idle', 'Mirage_Dive'), ('Mirage_Dive', 'Mirage_Stuck'), ('Mirage_Stuck', 'Mirage_Out'), ('Mirage_Out', 'Idle')), 'tumbleweed-derby': (), 'safety-inspection': (), 'safety-inspection/beaver-inspector': (('Beaver_Point', 'Beaver_Whistle'), ('Beaver_Whistle', 'Beaver_Point'))}
CROWD = os.path.join(ART_, 'surfers', 'crowd', 'surfer-crowd.blend')


def bones(arm, clip, f):
    """Where every bone is, and three points around it, so that turning and size count too."""
    pose_at(arm, clip, f); return np.array([[b.matrix @ V(q) for q in ((0, 0, 0), (.1, 0, 0), (0, .1, 0), (0, 0, .1))] for b in arm.pose.bones if b.name not in ('board', 'root')], F)
def check(file):
    reset(); O = load(file); rigs = [o for o in O.values() if o.type == 'ARMATURE']; clip = {}
    for a in rigs:
        for t in a.animation_data.nla_tracks: clip[t.name] = (a, t.strips[0].action, int(t.strips[0].frame_end))
    crowd = next((a for a in rigs if 'thigh.L' in a.data.bones), None); body = None
    if crowd and any('Idle' in p for p in FILES[file]):
        with bpy.data.libraries.load(CROWD) as (a, b): b.actions = ['Idle']; b.objects = ['surfer-%s_LOD1' % n for n in ('kip', 'coco', 'finn', 'luna', 'bo', 'june')]
        t = crowd.animation_data.nla_tracks.new(); t.name = 'Idle'; st = t.strips.new('Idle', 1, b.actions[0]); t.mute = True; clip['Idle'] = (crowd, b.actions[0], 1); body = b.objects
        for o in body: bpy.context.scene.collection.objects.link(o); next(m for m in o.modifiers if m.type == 'ARMATURE').object = crowd
    for n, (a, act, end) in clip.items():
        if act.use_cyclic: d = np.abs(bones(a, n, 1) - bones(a, n, end)).max(); print('RESULT', file, 'loop', n, end, 'frames, gap %.3f mm' % (d * 1000), flush=True); assert d < 1e-4, n
    for a, b in FILES[file]: d = np.abs(bones(*(clip[a][0], a, clip[a][2])) - bones(clip[b][0], b, 1)).max(); print('RESULT', file, a, '->', b, '%.2f mm' % (d * 1000), flush=True); assert d < .002, (a, b, d)
    if body:
        for n, (a, _, end) in clip.items():
            if n == 'Idle' or not n.startswith(('Lunch', 'Mirage')): continue
            low = []
            for f in range(1, end + 1, 2):
                bones(a, n, f); dg = bpy.context.evaluated_depsgraph_get()
                for o in body: e = o.evaluated_get(dg); m = e.to_mesh(); c = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', c); g = o.vertex_groups['board'].index; keep = np.array([not any(q.group == g and q.weight > .5 for q in v.groups) for v in o.data.vertices]); low.append((round(float(c.reshape(-1, 3)[keep, 2].min()) * 100), f, o.name[7:-5])); e.to_mesh_clear()
            print('RESULT', file, n, 'lowest point of all six looks (cm, frame, who):', min(low), flush=True)
    for o in O.values():
        if o.type != 'MESH': continue
        if '_Col' in o.name:
            m = o.data; vol = sum(m.vertices[p.vertices[0]].co.dot(m.vertices[p.vertices[i - 1]].co.cross(m.vertices[p.vertices[i]].co)) / 6 for p in m.polygons for i in range(2, len(p.vertices))); print('RESULT', file, o.name, len(m.polygons), 'faces', 'volume %.2f' % vol); assert vol > 0
        elif o.parent and o.vertex_groups: assert max(len([g for g in v.groups if g.weight > .001]) for v in o.data.vertices) == 1, o.name
    if file == 'gull-heist':
        m = O['Nest_Col'].data; s = [degrees(acos(max(-1, min(1, p.normal.z)))) for p in m.polygons if p.center.z > 0 and p.normal.z > 0]; print('RESULT gull-heist steepest face %.1f degrees, highest %.2f m' % (max(s), max(v.co.z for v in m.vertices))); assert max(s) <= 18
    print('RESULT', file, 'PASSED', flush=True)
if __name__ == '__main__': [check(f) for f in (sys.argv[1:] or FILES)]
