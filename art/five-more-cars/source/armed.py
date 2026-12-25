"""Pictures of the five cars, and of the two trucks, with their drivers and six weapons, standing where the game puts them.   armed.py <car>[,car...] [samples]   Writes work/armed_<car>.png"""
import json, sys
from base import *
from math import radians
A = ART + '/dragster/source/shots.py'; D = bpy.data; T = Matrix.Translation; RZ = lambda d: Matrix.Rotation(radians(d), 4, 'Z')
sys.path.insert(0, ART + '/car-places/source'); from parts import NEW
NEW = {**NEW, 'Coffin': 'last-weapons/sunscreen-slick', 'Cat': 'last-weapons/lightning-link', 'IroningBoard': 'last-weapons/ghost-cars', 'BabySeat': 'last-weapons/roof-tower'}
t = open(A, encoding='utf8').read(); exec(compile(t[t.index('def bring('):t.index('def pick(')], A, 'exec'))      # the dragster's own way of loading weapons and drivers
WHO = {'snow-cat': 'brrnard', 'popcorn-harvester': 'scaredy-crow', 'runaway-piano': 'bella-forte', 'lost-luggage': 'captain-jetlag', 'flying-saucer': 'auntie-gravity', 'tow-truck': 'tina-torque', 'ice-cream-truck': 'dj-coconut'}
SETS = {'snow-cat': ('Mortar', 'Octopus', 'Flamingo', 'SharkWasher', 'Ant_L', 'Tuba'), 'popcorn-harvester': ('Cat', 'JudgeDesk', 'Mortar', 'WaveTaps', 'Flamingo', 'MusicBlender'), 'runaway-piano': ('Mortar', 'Flamingo', 'Cat', 'PinballMachine', 'SharkWasher', 'JudgeDesk'),
        'lost-luggage': ('Octopus', 'PinballMachine', 'Ant_L', 'Tuba', 'Mortar', 'SharkWasher'), 'flying-saucer': ('LaserCat', 'Mortar', 'Octopus', 'WaveTaps', 'Podium', 'Flamingo'),
        'tow-truck': ('Mortar', 'Octopus', 'SharkWasher', 'Flamingo', 'Ant_L', 'Tuba'), 'ice-cream-truck': ('Mortar', 'Octopus', 'SharkWasher', 'Flamingo', 'Cat', 'Podium')}
FAR = {'tow-truck': 1.3, 'ice-cream-truck': 1.3}  # the trucks are bigger, so the camera stands further away
SIZE = .62


def places(car, L):
    P = json.load(open('%s/%s/places.json' % (ART, car)))['parts']

    def solve(got=()):
        if len(got) == len(L): return got
        for i, p in enumerate(P[L[len(got)]]['places']):
            if not any('%s %d' % (L[j], g + 1) in p['blocked_by'] for j, g in enumerate(got)):
                r = solve(got + (i,))
                if r is not None: return r
    return [(n, P[n]['places'][i]) for n, i in zip(L, solve())]


for car in sys.argv[1].split(','):
    bpy.ops.wm.open_mainfile(filepath='%s/%s/%s.blend' % (ART, car, car)); S = bpy.context.scene; ACT = bpy.data.collections.new('act'); S.collection.children.link(ACT); got = places(car, SETS[car]); need = {k for _, p in got for k in p.get('needs', ())}
    for o in S.objects: o.hide_render = '_LOD' in o.name or o.name.startswith('Rack_') and o.name not in need
    seat = D.objects['Spot_Driver'].matrix_world.translation.copy()
    for n, p in got:
        ms = weapon(n); at = V(p['at'])
        for k, m in enumerate(ms): put(m, T(V((-at.x, at.y, at.z)) if k else at) @ RZ(p['turn_z']) @ Matrix.Scale(SIZE, 4))
        print('RESULT', car, n, p['name'])
    o, acts = bring(ART + '/drivers/%s/%s.blend' % (WHO[car], WHO[car]), acts=lambda n: n.endswith('Drive')); rig = next(q for q in o if q.type == 'ARMATURE'); skin = [q for q in o if q.type == 'MESH' and q.find_armature() == rig]
    rig.animation_data.use_nla = False; rig.animation_data.action = acts[0]; rig.animation_data.action_slot = acts[0].slots[0]; S.frame_set(10); ms = freeze(skin); D.batch_remove(o); put(ms, T(seat))
    for v, at in (('rear', (3.6, 4.6, 2.9)), ('front', (-3.6, -4.8, 2.4))): quick(WORK + '/armed_%s_%s.png' % (car, v), tuple(FAR.get(car, 1.) * k for k in at), (0, .1, .95), 45, size=(800, 560), samples=int(sys.argv[2]) if len(sys.argv) > 2 else 12)
