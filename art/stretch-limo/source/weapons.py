"""Where all 41 weapon parts sit on the limo. The rule and the tests are those of ../../car-places, run from here with the limo as a seventh car, so none of its files change. Everything lands in ../work/places.
weapons.py sweeps [1/3]   the space the first 33 parts need through all their clips. 1/3 does every third file, so three can run side by side
weapons.py shapes         one light shape per part
weapons.py car            the limo with everything that moves on it, and ten drivers in their seated loops
weapons.py fit [new]      looks for places, tries every part in every place, then every possible set of six
weapons.py write          ../places.json, checked with the game's own way of choosing"""
import glob, hashlib, json, os, random, re, subprocess, sys
import numpy as np
SRC_ = os.path.dirname(os.path.abspath(__file__)); ROOT_ = os.path.dirname(SRC_); ART_ = os.path.dirname(ROOT_); CP = ART_ + '/car-places/source/'; W_ = ROOT_ + '/work/places/'; SW = W_ + 'sweeps'; os.makedirs(SW, exist_ok=True)
A_ = sys.argv[sys.argv.index('--') + 1:]; WHAT = A_[0]; sys.dont_write_bytecode = True
B = 180          # looks back at the player
both = lambda name, x, y, z, l=B, r=B: {'Left ' + name: ((x, y, z), l), 'Right ' + name: ((-x, y, z), r)}
DOOR = 2.15, 3.10          # nothing on it may be wider to one side or higher than this, so it drives into the water tank's garage (4.5 x 3.2 m) with everything on
# tried in this order where the view is the same. The trunk comes late: whatever stands there hides the tub and the star in it
FLAT = {**both('rear fender', .92, 2.20, 1.265), **both('running board, rear', 1.02, .72, .455, 90, -90), **both('running board, front', 1.02, -.30, .455, 90, -90), **both('side of the roof', .36, .46, 1.72), 'Roof, rear': ((0, .84, 1.725), B), 'Roof, front': ((0, .10, 1.725), B),
        'Rear step': ((0, 3.30, .53), B), 'Trunk': ((0, 2.98, 1.035), B), 'Passenger seat': ((.33, -.80, .93), B), **both('front fender', .84, -2.02, 1.265), 'Hood, rear': ((0, -1.74, 1.17), B), 'Hood, front': ((0, -2.36, 1.14), B)}
near = lambda x, y, z, d=(0, .06, -.06, .12, -.12): [((x, y + j, z + i), 0) for i in (0, .06, .12, .18) for j in d]
SPECIAL = {'WaveTaps': [('Both running boards', [((x, y, z), 0) for x in (1.02, 1.08, 1.14) for y in (.10, .30, .50, -.10) for z in (.72, .66, .78)]), ('Both running boards, rear', [((x, y, z), 0) for x in (1.02, 1.08, 1.14) for y in (.72, .62) for z in (.72, .66, .78)])],
           'HotSauce': [('Right trumpet', near(-.72, 3.30, .66)), ('Left trumpet', near(.72, 3.30, .66))], 'SauceDancer': [('Right trumpet', near(-.72, 3.30, .66)), ('Left trumpet', near(.72, 3.30, .66))],
           'SawFish': [('All four hubs', [((0, 0, 0), 0)])], 'Ant_L': [('Both headlights', near(.80, -3.05, 1.10))], 'TsunamiFlippers': [('Both running boards', [((0, y, z), 0) for y in (0, .15, .3, -.15) for z in (0, .06, .12, -.06)])],
           'PinballMachine': [('Whole roof', [((0, y, z), 0) for z in (1.74, 1.80, 1.86) for y in (.45, .55, .65, .75, .35)])]}
LIMO = dict(list=None, size=1, eye=(-.33, -.82, 1.62), cam=(0, 7.6, 3.6), hubs=[((s * 1.02, y, .48), 0 if s > 0 else 180) for y in (-2.15, 2.15) for s in (1, -1)], flat=FLAT, special=SPECIAL)


def tool(name, args, swaps=()):
    """Runs one of the car-places scripts with its work folder over here."""
    t = open(CP + name, encoding='utf8').read(); a = "W = ROOT + '/work/'"; assert a in t, name; t = t.replace(a, 'W = %r' % W_)
    for x, y in swaps: assert x in t, x; t = t.replace(x, y)
    sys.path.insert(0, CP); sys.argv = ['x', '--'] + args; exec(compile(t, CP + name, 'exec'), {'__file__': CP + name, '__name__': '__main__'})


if WHAT == 'sweeps':
    k, of = map(int, (A_ + ['1/1'])[1].split('/')); MW = ART_ + '/more-weapons/source'; __file__ = MW + '/places.py'; t = open(__file__, encoding='utf8').read(); sys.path.insert(0, MW); sys.argv = ['x', '--']
    i, j = t.index("exec(open(os.path.dirname"), t.index("from mathutils.bvhtree"); t = t[:i] + "exec(open(%r).read());ROOT=%r\n" % (MW + '/kit.py', ART_ + '/more-weapons') + t[j:]
    s = open(ART_ + '/super-weapons/source/sets.py', encoding='utf8').read(); exec(s[s.index('NEW={'):s.index('a="exec')])
    for n, f in (('Coffin', 'sunscreen-slick'), ('Cat', 'lightning-link'), ('IroningBoard', 'ghost-cars'), ('BabySeat', 'roof-tower')): NEW[n] = (dict(weapon=n, root=n, step=6, spots=[]), 'last-weapons/%s.blend' % f)
    a = "exec(open(SRC+'/place_list.py').read())"; b = "MEM=ROOT+'/work/sweeps'"; assert a in t and b in t
    more = "\nfor n_,(p_,f_) in NEW.items():\n if n_ not in PARTS:PARTS[n_]=p_;FILES.setdefault(f_,[]).append(n_)\nfor q_ in PARTS.values():q_['spots']=[]\nFILES=dict(list(FILES.items())[%d::%d])\n" % (k - 1, of)
    t = t.replace(a, a + more).replace(b, 'MEM=%r' % SW); exec(t[:t.index("load(ART+'/hero-buggy/buggy.blend")]); print('RESULT swept', sorted(SHAPE))
elif WHAT == 'shapes':
    a = "g = [ART + '/last-weapons/work/sweep_%s.pickle' % n]; g = [x for x in g if os.path.exists(x)] or sorted(glob.glob(ART + '/more-weapons/work/sweeps/%s-*.pickle' % n)"
    tool('shapes.py', A_[1:], [(a, "g = sorted(glob.glob(%r %% n)" % (SW + '/%s-*.pickle'))]); subprocess.run(['cc', '-O2', '-o', W_ + 'sets', CP + 'sets.c'], check=True)
elif WHAT == 'car':
    from load import *
    t = open(CP + 'cars.py', encoding='utf8').read(); exec(t[t.index('def thin('):t.index('def seated(')]); reset(); O = limo((A_ + ['stretch-limo.blend'])[1])
    PI = 'CarpetRoll TubWater Famous Flag_L Flag_R Plant'.split(); add('body car', *mesh([O['Body'], O['Cockpit']])); M_ = {}
    def also(name, obs): p, f = mesh(obs); q = M_.setdefault(name, [[], [], 0]); q[0].append(p); q[1].append(f + q[2]); q[2] += len(p)
    for k in range(9): pose(O, (0, 0, 0, 0), 0, 0, k * 40, 1, [(0, 0), (8, 0), (-8, 0), (0, 8), (0, -8)][k % 5], flags=((k - 4) * 15,) * 2, plant=[(0, 0), (14, 0), (-14, 0), (0, 14), (0, -14)][k % 5]); [also(n, [O[n]]) for n in PI]
    # full steering at every height, and the wheels are round enough to be drawn once per pose
    for e in 'FR':
        for up in (-DN, 0, UP):
            for st in ((-1, -.5, 0, .5, 1) if e == 'F' else (0,)): pose(O, (up,) * 4, st * LOCK); also('wheels', [o for n, o in O.items() if n.startswith(('Wheel_' + e, 'Caliper_' + e))]); also('axles', [o for n, o in O.items() if n.split('_')[-1][0] == e and n.split('_')[0] in ('Axle', 'Shaft', 'Link', 'Spring', 'ShockTop', 'ShockRod')])
    for n, (p, f, _) in M_.items(): add('moving ' + n, np.concatenate(p), np.concatenate(f))
    for d in sorted(os.listdir(ART + '/drivers')):
        path = ART + '/drivers/%s/%s.blend' % (d, d)
        if not os.path.exists(path): continue
        with bpy.data.libraries.load(path) as (x, y): y.objects = x.objects; y.actions = [n for n in x.actions if 'Seated' in n or n.endswith('Drive')]
        for o in y.objects: bpy.context.scene.collection.objects.link(o)
        rig = next(o for o in y.objects if o.type == 'ARMATURE'); sk = next(o for o in y.objects if o.type == 'MESH' and o.find_armature() == rig); rig.animation_data.use_nla = False; rig.location = C; P, F, k = [], [], 0
        for act in y.actions:
            rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]
            for f in range(1, int(act.frame_range[1]) + 1, 5): bpy.context.scene.frame_set(f); p, q = mesh([sk]); P.append(p); F.append(q + k); k += len(p)
        add('driver ' + d, np.concatenate(P), np.concatenate(F)); [bpy.data.objects.remove(o) for o in y.objects]
    # the small aerial with the effect charms keeps its own spot
    r = .05; ring = [(AERIAL.x + r * cos(i * pi / 4), AERIAL.y + r * sin(i * pi / 4), z) for z in (AERIAL.z + .03, AERIAL.z + .95) for i in range(8)]; add('moving aerial', np.array(ring), [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [tuple(range(8, 16))])
    dr = [n for n in OUT if n.startswith('driver')]; assert len(dr) == 10, dr
    for n, (v, f) in OUT.items(): print('RESULT', n, ' '.join('%s %.2f..%.2f' % (c, v[:, i].min(), v[:, i].max()) for i, c in enumerate('xyz')), len(f))
    np.savez_compressed(W_ + 'car_stretch-limo.npz', **{'%s|%s' % (n, k): x for n, q in OUT.items() for k, x in zip('vf', q)})
elif WHAT == 'fit':
    # look 1/4 only searches for places, with a triangle every 4 cm and in steps of 12 cm, for every fourth part, so four can run side by side. fit without look reads what they found
    sys.path.insert(0, CP); import bpy, spots; from parts import PARTS; car = 'stretch-limo'; LIMO['look'] = tuple(n for n in PARTS if n not in SPECIAL); spots.RANK = lambda n, w: (list(FLAT).index(w) - 3 * list(PARTS).index(n)) % 10 if w in list(FLAT)[:10] else 99          # every part starts looking somewhere else, so a car that is half full doesn't look lopsided
    swaps = [('key=lambda r: round(2 * r[1][\'cam\'] + r[1][\'eye\'], 1)', 'key=lambda r: (round(2 * r[1][\'cam\'] + r[1][\'eye\'], 1), spots.RANK(n, r[1][\'name\']))'), ("e['cam'] > .25)", "e['cam'] > .25 or not only_one and (max(-q.lo[0], q.hi[0]) > %s or q.hi[2] > %s))" % DOOR)]; dump = "json.dump(FOUND, open(W + 'found_%s.json' % car, 'w'))"
    if 'look' in A_: k, of = map(int, A_[A_.index('look') + 1].split('/')); LIMO.update(look=LIMO['look'][k - 1::of], special={}, coarse=.04); swaps = [('.01, .06) for d', '.01, .12) for d'), ('k = \'%s|%s|%s\' % (n, p, a)', 'k = \'%s|%s|%s\' % (n, p, a); print(\'RESULT try\', n, name, round(time.time() - T0), flush=True)'), (dump, "json.dump(FOUND, open(W + 'found_%s_%d.json' % (car, " + str(k) + "), 'w')); print('RESULT %.0f s' % (time.time() - T0)); sys.exit()")]
    else:
        F_ = {}; [F_.update(json.load(open(p))) for p in sorted(glob.glob(W_ + 'found_stretch-limo_*.json'))]; json.dump(F_, open(W_ + 'found_stretch-limo.json', 'w'))
    spots.CARS[car] = LIMO; tool('fit.py', [car] + [a for a in A_[1:] if a == 'new'], swaps)
elif WHAT == 'write':
    # like car-places/source/write.py and verify.py, for this one car
    sys.path.insert(0, CP); from parts import PARTS, gone; d = json.load(open(W_ + 'fit_stretch-limo.json')); assert not d['fails'], d['fails'][:3]; P = d['places']; assert all(P[n] for n in PARTS)
    note = "Blender axes, stretch limo space, metres and degrees about Z. Use the first place that is not blocked by a part already on the car. If that fails, move the others: there is always an answer for any six weapons. Made by source/weapons.py with the tests of car-places."
    parts = {n: {'weapon': PARTS[n][0], 'replaces': list(gone(n)), 'places': [{'name': p['name'], 'at': [round(x, 3) for x in p['at']], 'turn_z': p['turn'], 'blocked_by': ['%s %d' % (b.split('|')[0], int(b.split('|')[1]) + 1) for b in p['blocked']]} for p in P[n]]} for n in PARTS}
    parts['SawFish']['each'] = [{'at': [round(x, 3) for x in h], 'turn_z': a} for h, a in LIMO['hubs']]
    for n in ('Ant_L', 'WaveTaps'): x, y, z = parts[n]['places'][0]['at']; parts[n]['each'] = [{'at': [s * x, y, z], 'turn_z': 0} for s in (1, -1)]
    for n in PARTS:
        for i, p in enumerate(parts[n]['places']):
            for b in p['blocked_by']: m, j = b.rsplit(' ', 1); assert '%s %d' % (n, i + 1) in parts[m]['places'][int(j) - 1]['blocked_by'], (n, i, b)
    json.dump({'note': note, 'parts': parts}, open(ROOT_ + '/places.json', 'w'), indent=1); print('RESULT', sum(len(q['places']) for q in parts.values()), 'places for', len(parts), 'parts'); random.seed(4); N = bad = moved = 0
    def solve(L, got=()):
        k = len(got)
        if k == len(L): return got
        for i, p in enumerate(parts[L[k]]['places']):
            if not any('%s %d' % (L[j], got[j] + 1) in p['blocked_by'] for j in range(k)):
                r = solve(L, got + (i,))
                if r is not None: return r
    while N < 20000:
        L = random.sample(list(parts), 6)
        if any(g in L for x in L for g in parts[x]['replaces']): continue
        N += 1; r = solve(L); bad += r is None; moved += r is not None and any(r)
    print('RESULT', N, 'random sets the way the game chooses, without a place', bad, '| not all in their first place %d%%' % (100 * moved / N))
