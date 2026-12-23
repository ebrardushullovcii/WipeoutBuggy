"""Plays every frame of every clip and looks for gear going through anything, or coming loose. python poke.py small|kite|carrier|breaker
Numbers are cm, at the frame where it is worst: how deep gear and body are inside each other, how much more that is than while standing still, and the lowest point compared with the coast."""
import json, os, sys, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import coast
from kit import *
from mathutils.bvhtree import BVHTree
which = sys.argv[-1]; T0 = time.time(); FILE = {'small': 'small-surfer', 'kite': 'kite-surfer', 'carrier': 'crowd-carrier', 'breaker': 'tower-breaker'}[which]; old = os.path.join(coast.ART, 'surfers/animated', FILE + '.blend') if which == 'breaker' else os.path.join(coast.COAST, FILE + '.blend')
PAIRS = {'small': 'lolly-head lolly-goggles lolly-arms goggles-arms goggles-body goggles-legs', 'kite': 'cutlery-vulture_head cutlery-wings cutlery-cords napkin-cords napkin-wedgie napkin-head vulture_head-cords vulture_head-wings vulture_head-head vulture_head-arms garnish-arms garnish-wedgie garnish-cords plate-legs plate-body plate-head tail-body tail-wedgie tail-head',
         'carrier': 'flowers-peeking_kids flowers-pockets flowers-gaps flowers-sleeves flowers-disguise flowers-coat hat-disguise hat-collar hat-sleeves coat-peeking_kids coat-sleeves coat-belt', 'breaker': 'shirt-head apron-shirt apron-shorts apron-legs apron-arms apron-head apron-mitts ties-shorts ties-shirt ties-arms ties-legs ties-hair mitts-head mitts-hair mitts-shirt mitts-legs mitts-shorts mitts-egg egg-hair egg-arms'}[which].split()
if which == 'breaker': bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, 'tower-breaker-desert.blend')); o = bpy.data.objects['tower-breaker_LOD0']; tags = json.loads(o['part']); arm = bpy.data.objects[FILE]
else:
    reset(); coast.pictures(); Paint.flat = True; E = __import__({'kite': 'vulture', 'carrier': 'cactus'}.get(which, which)).ENEMY; g = E['build'](); o = g.build('new'); tags = g.tag
    with bpy.data.libraries.load(old) as (x, y): y.objects = [FILE]
    arm = y.objects[0]; bpy.context.scene.collection.objects.link(arm)
with bpy.data.libraries.load(old) as (x, y): y.objects = [FILE + '_LOD0']
bones = [b.name for b in arm.data.bones]; rest = {b.name: np.linalg.inv(np.array(b.matrix_local)) for b in arm.data.bones}
def skin(o):
    m = o.data; v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); W = np.zeros((len(m.vertices), len(bones))); names = [bones.index(q.name) for q in o.vertex_groups]
    for q in m.vertices:
        for k in q.groups: W[q.index, names[k.group]] = k.weight
    return np.c_[v.reshape(-1, 3), np.ones(len(m.vertices))], W / W.sum(1, keepdims=True)
new, was = skin(o), skin(y.objects[0]); tracks = arm.animation_data.nla_tracks if arm.animation_data else []; clips = {t.name: int(t.strips[0].frame_end) for t in tracks} or {a.name: int(a.frame_range[1]) for a in bpy.data.actions if '.' not in a.name}; F = {}
for p, t in zip(o.data.polygons, tags): F.setdefault(t.replace(' ', '_'), []).append(tuple(p.vertices))
PAIRS = [tuple(p.split('-')) for p in PAIRS if all(q in F for q in p.split('-'))]
def deep(P, T, a, b):
    h = T[a].overlap(T[b]); d = 0
    for q, s, r in ((a, 0, b), (b, 1, a)):
        for i in {v for k in h for v in F[q][k[s]]}:
            co, no, _, e = T[r].find_nearest(P[i], .3)
            if co and (P[i] - co).dot(no) < 0: d = max(d, e)
    return d * 100
def look(M): P = [V(q) for q in np.einsum('vb,bij,vj->vi', new[1], M[:, :3], new[0], optimize=True)]; T = {k: BVHTree.FromPolygons(P, F[k]) for k in {q for p in PAIRS for q in p}}; return {p: deep(P, T, *p) for p in PAIRS}, min(q.z for q in P)
base = look(np.stack([np.eye(4)] * len(bones)))[0]; worst = {p: (0, '', 0) for p in PAIRS}; low = {}
for c, n in clips.items():
    lo = [9, 9]
    for f in range(1, n + 1):
        if len(tracks): use(arm, c, f)
        else: a = bpy.data.actions[c]; arm.animation_data_create(); arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]; bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
        M = np.stack([np.array(arm.pose.bones[b].matrix) @ rest[b] for b in bones]); r, z = look(M); zo = float(np.einsum('vb,bij,vj->vi', was[1], M[:, :3], was[0], optimize=True)[:, 2].min()); lo = [min(lo[0], z), min(lo[1], zo)]
        for p, d in r.items():
            if d > worst[p][0]: worst[p] = (d, c, f)
    low[c] = lo
    for b in arm.pose.bones: b.matrix_basis.identity()
for p, (d, c, f) in worst.items(): print('POKE %-8s %-26s %5.1f cm in %s %s, standing still %.1f' % (which, ' and '.join(p), d, c, f, base[p]))
print('LOWEST', which, {c: '%.0f, coast %.0f' % (a * 100, b * 100) for c, (a, b) in low.items()}, round(time.time() - T0), 's')
