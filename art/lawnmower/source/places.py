"""Places for all 41 weapon parts on the mower, 0.62 times as big, like on the motorcycle. The rule, the test and the format are those of art/car-places, which is only read. Everything it writes on the way lands in ../work/places.

python places.py shapes <part> ...   the space these parts need through all their clips (no names: all 41, about 4 minutes)
python places.py racks               lawnmower-racks.blend
python places.py car                 the mower with everything that moves, and ten drivers
python places.py fit                 every part in every place, then every set of six
python places.py write               ../places.json, refused if one set of six finds no place, and 20,000 random sets picked like the game does"""
import os, sys
SRC_ = os.path.dirname(os.path.abspath(__file__)); HOME_ = os.path.dirname(SRC_); ART = os.path.dirname(HOME_); CP = os.path.join(ART, 'car-places', 'source'); W = os.path.join(HOME_, 'work', 'places', ''); os.makedirs(W, exist_ok=True); sys.path.insert(0, CP); sys.dont_write_bytecode = True
from parts import PARTS, NEW, gone
import spots
STEP, ASK = sys.argv[1], sys.argv[2:]; sys.argv = sys.argv[:1]
both = lambda n, c, s, L: {n + '_L': (c, s, L), n + '_R': ((-c[0], *c[1:]), s, [(-x, y, z) for x, y, z in L])}
RACKS = {'Front': ((0, -1.90, .66), (.27, .24), [(.22, -1.42, .605), (-.22, -1.42, .605), (.16, -1.47, .475), (-.16, -1.47, .475)]), 'Rear': ((0, 2.17, .52), (.27, .24), [(.30, 1.56, .465), (-.30, 1.56, .465)]),
         'Shelf': ((0, 2.17, 1.46), (.27, .24), [(.20, 2.17, .52), (-.20, 2.17, .52)]), 'Roof': ((0, .09, 2.13), (.74, .30), [(.405, .28, 2.06), (-.405, .28, 2.06), (.405, -.09, 2.06), (-.405, -.09, 2.06)]),
         **both('Side', (1.04, -.06, .58), (.25, .24), [(.56, -.22, .50), (.56, .10, .50)]), **both('Fender', (.98, .86, 1.17), (.25, .24), [(.76, .72, 1.09), (.76, .96, 1.09)]), **both('Wing', (.80, -1.00, .93), (.21, .22), [(.60, -.90, .76), (.60, -1.06, .76)])}
hub = [((s * x, y, z), 0 if s > 0 else 180) for x, y, z in ((.735, -.95, .30), (.89, .85, .48)) for s in (1, -1)]
grid = lambda xs, ys, zs, a=0: [((x, y, z), a) for z in zs for x in xs for y in ys]
spots.CARS['lawnmower'] = dict(list=None, size=.62, reach=.18, eye=(-.03, -.02, 1.62), cam=(0, 5.6, 3.1), hubs=hub, rides={'SawFish': 'wheels', 'Ant_L': '-'},
    look=tuple(n for n in PARTS if n not in ('WaveTaps', 'HotSauce', 'SauceDancer', 'SawFish', 'Ant_L', 'TsunamiFlippers', 'PinballMachine')), flat={
        'Roof, middle': ((0, .09, 2.10), 180), 'Left rear fender': ((.98, .86, 1.17), 180), 'Right rear fender': ((-.98, .86, 1.17), 180), 'Rear rack': ((0, 2.17, .52), 180), 'Left step': ((1.04, -.06, .58), 180), 'Right step': ((-1.04, -.06, .58), 180), 'Shelf above the hitch': ((0, 2.17, 1.46), 180),
        'Roof rack, left': ((.45, .09, 2.13), 180), 'Roof rack, right': ((-.45, .09, 2.13), 180), 'Left front fender': ((.80, -1.00, .93), 180), 'Right front fender': ((-.80, -1.00, .93), 180), 'Front rack': ((0, -1.90, .66), 180), 'Hood': ((0, -.95, 1.09), 180)},
    rack={'Left rear fender': ('Fender_L',), 'Right rear fender': ('Fender_R',), 'Rear rack': ('Rear',), 'Rear rack, whole': ('Rear',), 'Left step': ('Side_L',), 'Right step': ('Side_R',), 'Shelf above the hitch': ('Rear', 'Shelf'), 'Shelf, whole': ('Rear', 'Shelf'), 'Roof rack, left': ('Roof',), 'Roof rack, right': ('Roof',), 'Roof rack, whole': ('Roof',),
          'Left front fender': ('Wing_L',), 'Right front fender': ('Wing_R',), 'Front rack': ('Front',), 'Front rack, whole': ('Front',)},
    special={'WaveTaps': [('Both steps', grid((.64, .72, .80), (-.05, .05, -.15), (.52, .60, .66))), ('Both rear corners', grid((.62, .70, .78), (1.62, 1.72), (.55, .65, .75))), ('Both front corners', grid((.55, .65, .75), (-1.60, -1.72), (.60, .70)))],
        'HotSauce': [('Right rear corner', grid((-.62, -.70, -.78), (1.62, 1.72), (.60, .70, .80))), ('Left rear corner', grid((.62, .70, .78), (1.62, 1.72), (.60, .70, .80)))], 'SauceDancer': [('Right rear corner', grid((-.62, -.70, -.78), (1.62, 1.72, 1.82), (.60, .70, .80))), ('Left rear corner', grid((.62, .70, .78), (1.62, 1.72, 1.82), (.60, .70, .80)))],
        'SawFish': [('All four hubs', [((0, 0, 0), 0)])], 'Ant_L': [('Both headlights', grid((.225, .25), (-1.47, -1.50, -1.54), (.955, .99, 1.03))), ('Both front fenders', grid((.55, .60), (-1.30, -1.20, -1.10), (.80, .86, .92)))],
        'TsunamiFlippers': [('Both sides, middle', [((x, y, z), 0) for x in (0, .1, .2, .3) for z in (0, .1, .2) for y in (-.05, .05, -.15)]), ('Both sides, back', [((x, y, z), 0) for x in (0, .1, .2, .3) for z in (0, .1, .2) for y in (1.7, 1.85)]), ('Both sides, high', [((x, y, z), 0) for x in (0, .1, .2, .3) for z in (.7, .85, 1.0) for y in (.8, 1.0, 1.2)])],
        'PinballMachine': [('Roof rack, whole', grid((0,), (.09, .2, 0), (2.14, 2.2), 0)), ('Rear rack, whole', grid((0,), (2.4, 2.5, 2.3), (.54, .60), 0)), ('Shelf, whole', grid((0,), (2.2, 2.3, 2.4), (1.48, 1.54), 0)), ('Front rack, whole', grid((0,), (-2.1, -2.2), (.68, .74), 0))]})


def run(name, *swaps, **more):
    """One of the scripts of car-places, writing into this folder."""
    s = open(os.path.join(CP, name + '.py'), encoding='utf8').read()
    for a, b in swaps: assert a in s, a; s = s.replace(a, b)
    exec(compile(s, name + '.py', 'exec'), {'__file__': os.path.join(CP, name + '.py'), '__name__': '__main__', **more})


HERE_W = ("W = ROOT + '/work/'", 'W = %r' % W)
if STEP == 'shapes':
    # car-places took the first 33 from work folders that only exist on one computer. Here all 41 are measured from their finished files
    G = {}; exec(open(ART + '/more-weapons/source/place_list.py', encoding='utf8').read(), G); FILE = {n: f for f, q in G['FILES'].items() for n in q}; INFO = G['PARTS']
    FILE.update({'Coffin': 'last-weapons/sunscreen-slick.blend', 'Cat': 'last-weapons/lightning-link.blend', 'IroningBoard': 'last-weapons/ghost-cars.blend', 'BabySeat': 'last-weapons/roof-tower.blend', **{n: f + '.blend' for n, f in NEW.items()}})
    H = {'__file__': os.path.join(CP, 'shapes.py'), '__name__': 'x'}; s = open(os.path.join(CP, 'shapes.py'), encoding='utf8').read(); s = s[:s.index('for n in PARTS:')].replace(*HERE_W); exec(compile(s, 'shapes.py', 'exec'), H); bpy, np, thin, save = (H[k] for k in ('bpy', 'np', 'thin', 'save'))
    for n in ASK or PARTS:
        q = INFO.get(n, {}); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
        with bpy.data.libraries.load(ART + '/' + FILE[n]) as (a, b): b.objects = a.objects
        for o in b.objects:
            if o: S.collection.objects.link(o)
        bpy.context.view_layer.update(); P, F, k = [], [], 0
        for root, shift in ((q.get('root', n), (0, 0, 0)), (q.get('root2'), q.get('shift2'))):
            if not root: continue
            r = bpy.data.objects[root]; obs = [o for o in [r, *r.children_recursive] if o.type == 'MESH' and not any(x in o.name for x in ('_LOD', 'HitchArms', 'BumperArms', 'RoofArms', 'Beam'))]; rigs = [o for o in [r, *r.children_recursive] if o.animation_data]
            for o in obs: o.hide_viewport = False; o.hide_set(False)
            clips = [c for c in sorted({t.name for o in rigs for t in o.animation_data.nla_tracks}) if c not in q.get('skip', ())]
            for c in clips or [None]:
                end = 1
                for o in rigs:
                    for t in o.animation_data.nla_tracks:
                        t.mute = t.name != c
                        if t.name == c: end = max(end, int(t.strips[0].frame_end))
                for fr in range(1, end + 1, 4 if end > 30 else 2):
                    S.frame_set(fr); dg = bpy.context.evaluated_depsgraph_get(); inv = r.matrix_world.inverted()
                    for o in obs:
                        e = o.evaluated_get(dg); m = e.to_mesh(); m.calc_loop_triangles(); p = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', p); f = np.empty(len(m.loop_triangles) * 3, np.int64); m.loop_triangles.foreach_get('vertices', f); M = np.array(inv @ e.matrix_world); P.append(p.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3] + np.array(shift)); F.append(f.reshape(-1, 3) + k); k += len(P[-1]); e.to_mesh_clear()
                a, b = thin(np.concatenate(P), np.concatenate(F)); P, F, k = [a.astype(float)], [b.astype(np.int64)], len(a)
        P, F = P[0], F[0]
        many = [((x, 0, 0), 0) for x in (-.235, 0, .235)] if n == 'BabySeat' else q.get('copies')                     # three babies at the highest level, a saw fish at every wheel
        if many: V_, F_ = [], []; [(V_.append(H['np'].asarray(P) @ np.array(((np.cos(np.radians(t)), np.sin(np.radians(t)), 0), (-np.sin(np.radians(t)), np.cos(np.radians(t)), 0), (0, 0, 1))) + np.array(c)), F_.append(F + i * len(P))) for i, (c, t) in enumerate(many)]; P, F = np.concatenate(V_), np.concatenate(F_)
        print('RESULT', n, clips); save(n, P, F)
if STEP == 'racks':
    s = open(os.path.join(CP, 'racks.py'), encoding='utf8').read(); a, b = s.index('RACKS='), s.index("if __name__=="); s = s[:a] + 'RACKS=%r\n' % RACKS + s[b:]
    for x, y in (("WORK+'/rack_%s.npz'%n", '%r+"rack_%%s.npz"%%n' % W), ("ROOT+'/motorcycle-racks", "%r+'/lawnmower-racks" % HOME_), ('Motorcycle racks', 'Lawnmower racks'), ("bpy.ops.file.pack_all();", "[bpy.data.objects.__getitem__(n) for n in ()];bpy.ops.file.pack_all();[(setattr(i,'filepath_raw','//'+i.name),[setattr(p,'filepath','//'+i.name) for p in i.packed_files]) for i in bpy.data.images if i.packed_file];bpy.context.preferences.filepaths.save_version=0;")): assert x in s, x; s = s.replace(x, y)
    exec(compile(s, 'racks.py', 'exec'), {'__file__': os.path.join(CP, 'racks.py'), '__name__': '__main__'})
if STEP == 'car':
    s = open(os.path.join(CP, 'cars.py'), encoding='utf8').read(); s = s[:s.index("if car in ('monster-truck'")].replace(*HERE_W).replace("car = sys.argv[sys.argv.index('--') + 1]", "car = 'lawnmower'"); H = {'__file__': os.path.join(CP, 'cars.py'), '__name__': 'x'}; exec(compile(s, 'cars.py', 'exec'), H); add, mesh, np, bpy = (H[k] for k in ('add', 'mesh', 'np', 'bpy'))
    bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; sys.path.insert(0, SRC_)
    with bpy.data.libraries.load(HOME_ + '/lawnmower.blend') as (a, b): b.objects = [n for n in a.objects if 'LOD' not in n and not n.startswith('Spot')]
    O = {o.name: o for o in b.objects if o}; [S.collection.objects.link(o) for o in O.values()]; from place import pose, UP, DN, LOCK, C
    O = {n: o for n, o in O.items() if o.type == 'MESH'}; [setattr(o, 'parent', None) for o in O.values()]; pose(O); add('body Body', *mesh([O['Body']])); add('body Cockpit', *mesh([O['Cockpit']])); add('body Deck', *mesh([O['Deck']])); add('body GrassBag', *mesh([O['GrassBag']])); add('body Gnome', *mesh([O['Gnome']]))

    def moving(name, obs, poses):
        V_, F_, k = [], [], 0
        for q in poses: pose(O, **q); P, F = mesh([O[n] for n in obs]); V_.append(P); F_.append(F + k); k += len(P)
        add('moving ' + name, np.concatenate(V_), np.concatenate(F_)); pose(O)
    moving('wheels', [n for n in O if n.startswith(('Wheel', 'Caliper', 'Axle'))], [dict(lift=(z,) * 4, steer=s * LOCK, spin=12 * s) for z in (-DN, 0, UP) for s in (-1, -.5, 0, .5, 1)])
    moving('full bag', ['GrassBag'], [dict(full=f) for f in (.5, 1)]); moving('gnome', ['Gnome'], [dict(nod=a) for a in (-14, 14)]); moving('flap and blades', ['ChuteFlap', 'Blades', 'Deck'], [dict(flap=a, blades=a * 2, drop=d) for a in (0, 45, 90) for d in (0, 1)])
    for d in sorted(n for n in os.listdir(ART + '/drivers') if os.path.exists(ART + '/drivers/%s/%s.blend' % (n, n))):
        with bpy.data.libraries.load(ART + '/drivers/%s/%s.blend' % (d, d)) as (a, b): b.objects = a.objects; b.actions = [n for n in a.actions if 'Seated' in n or n.endswith('Drive')]
        for o in b.objects: S.collection.objects.link(o)
        rig = next(o for o in b.objects if o.type == 'ARMATURE'); sk = [o for o in b.objects if o.type == 'MESH' and o.find_armature() == rig]; rig.animation_data.use_nla = False; rig.location = C; V_, F_, k = [], [], 0
        for act in b.actions:
            rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
            for f in range(1, int(act.frame_range[1]) + 1, 5): S.frame_set(f); P, F = mesh(sk); V_.append(P); F_.append(F + k); k += len(P)
        add('driver ' + d, np.concatenate(V_), np.concatenate(F_)); [bpy.data.objects.remove(o) for o in b.objects]
    OUT = H['OUT']; assert len([n for n in OUT if n.startswith('driver')]) == 10; [print('RESULT', n, ' '.join('%s %.2f..%.2f' % (c, v[:, i].min(), v[:, i].max()) for i, c in enumerate('xyz')), len(f)) for n, (v, f) in OUT.items()]
    np.savez_compressed(W + 'car_lawnmower.npz', **{'%s|%s' % (n, k): x for n, q in OUT.items() for k, x in zip('vf', q)})
if STEP == 'fit':
    import bpy, subprocess
    if not os.path.exists(W + 'sets'): subprocess.run(['cc', '-O2', '-o', W + 'sets', os.path.join(CP, 'sets.c')], check=True)
    sys.argv = ['fit.py', '--', 'lawnmower', *ASK]; run('fit', ("W = ROOT + '/work/'", 'W = %r' % W))
if STEP == 'write':
    import json, random
    d = json.load(open(W + 'fit_lawnmower.json')); assert not d['fails'], d['fails'][:3]; P = d['places']; assert all(P[n] for n in PARTS); random.seed(4)
    note = 'Blender axes, lawnmower space, metres and degrees about Z. Use the first place that is not blocked by a part already on the car. If that fails, move the others: there is always an answer for any six weapons. The parts are drawn 0.62 times as big here. needs: these racks from lawnmower-racks have to be shown while a part stands there. Made by source/places.py.'
    parts = {n: {'weapon': PARTS[n][0], 'replaces': list(gone(n)), 'places': [dict({'name': p['name'], 'at': [round(x, 3) for x in p['at']], 'turn_z': p['turn'], 'blocked_by': ['%s %d' % (b.split('|')[0], int(b.split('|')[1]) + 1) for b in p['blocked']]}, **({'needs': p['racks']} if p.get('racks') else {})) for p in P[n]]} for n in PARTS}
    parts['SawFish']['each'] = [{'at': [round(x, 3) for x in h], 'turn_z': a} for h, a in hub]
    for n in ('Ant_L', 'WaveTaps'): x, y, z = parts[n]['places'][0]['at']; parts[n]['each'] = [{'at': [s * x, y, z], 'turn_z': 0} for s in (1, -1)]
    for n in PARTS:
        for i, p in enumerate(parts[n]['places']):
            for b in p['blocked_by']: m, j = b.rsplit(' ', 1); assert '%s %d' % (n, i + 1) in parts[m]['places'][int(j) - 1]['blocked_by'], (n, i, b)

    def solve(L, got=()):
        k = len(got)
        if k == len(L): return got
        for i, p in enumerate(parts[L[k]]['places']):
            if not any('%s %d' % (L[j], got[j] + 1) in p['blocked_by'] for j in range(k)):
                r = solve(L, got + (i,))
                if r is not None: return r
    n = bad = 0
    while n < 20000:
        L = random.sample(list(parts), 6)
        if any(g in L for x in L for g in parts[x]['replaces']): continue
        n += 1; bad += solve(L) is None
    assert not bad, bad; json.dump({'note': note, 'parts': parts}, open(HOME_ + '/places.json', 'w'), indent=1); print('RESULT', sum(len(q['places']) for q in parts.values()), 'places,', n, 'random sets, without a place', bad)
if STEP == 'rackcheck':
    # the racks against everything that moves, all drivers and each other
    import numpy as np, bpy; from mathutils.bvhtree import BVHTree
    z = np.load(W + 'car_lawnmower.npz'); T = {n[:-2]: BVHTree.FromPolygons(z[n].tolist(), z[n[:-2] + '|f'].tolist()) for n in z.files if n.endswith('|v')}; R = {k: (lambda r: BVHTree.FromPolygons(r['v'].tolist(), r['f'].tolist()))(np.load(W + 'rack_%s.npz' % k)) for k in RACKS}; bad = {}
    for k, t in R.items():
        for n, q in [*T.items(), *(('rack ' + m, u) for m, u in R.items() if m > k)]:
            c = t.overlap(q)
            if c: bad['%s / %s' % (k, n)] = len(c)
    print('RESULT racks touch', bad)
