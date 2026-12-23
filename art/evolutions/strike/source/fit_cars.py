# Where the evolved parts sit on all six cars. Runs the tests of car-places with the evolved coffin and snowman in place of the old ones, and lists what changes:
# python run.py fit_cars.py shapes, then python run.py fit_cars.py <car>, for hero-buggy, monster-truck, ice-cream-truck, tow-truck, motorcycle and shopping-cart.
# Run parts.py and sweeps.py first, they measure the space of every part. Writes only into work/places, places.json of the cars stay as they are.
import glob, json, os, pickle, subprocess, sys
import numpy as np
ROOT_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ART_ = os.path.dirname(os.path.dirname(ROOT_)); SRC_ = ART_ + '/car-places/source/'; W_ = ROOT_ + '/work/places/'; os.makedirs(W_, exist_ok=True); WHAT = sys.argv[sys.argv.index('--') + 1]; NEW_ = {'Coffin': 'CoffinBall', 'Snowman': 'SnowmanGerm'}
def tool(name, args, swaps=()):
    t = open(SRC_ + name, encoding='utf8').read(); a = "W = ROOT + '/work/'"; assert a in t, name; t = t.replace(a, 'W = %r' % W_)
    for x, y in swaps: assert x in t, x; t = t.replace(x, y)
    sys.argv = ['x', '--'] + args; exec(compile(t, SRC_ + name, 'exec'), {'__file__': SRC_ + name, '__name__': '__main__'})
if WHAT == 'shapes':
    tool('shapes.py', [], [("g = [ART + '/last-weapons/work/sweep_%s.pickle' % n]; g = [x for x in g if os.path.exists(x)] or sorted(glob.glob(ART + '/more-weapons/work/sweeps/%s-*.pickle' % n)", "g = sorted(glob.glob(%r %% %r.get(n, n))" % (ROOT_ + '/work/sweeps/%s-*.pickle', NEW_))])
    import bpy; bpy.ops.wm.open_mainfile(filepath=ART_ + '/car-places/motorcycle-racks.blend')
    for o in bpy.data.objects:
        if o.name.startswith('Rack_'): o.data.calc_loop_triangles(); np.savez_compressed(W_ + 'rack_%s.npz' % o.name[5:], v=np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices], np.float32), f=np.array([t.vertices[:] for t in o.data.loop_triangles], np.int32))
    subprocess.run(['cc', '-O2', '-o', W_ + 'sets', SRC_ + 'sets.c'], check=True)
else:
    if not os.path.exists(W_ + 'car_%s.npz' % WHAT): tool('cars.py', [WHAT])
    else:
        # on the buggy the passenger bumps into two neighbours, so the snowman gets a second pair of places, 16 cm further back
        more = "old = {n: len(q) for n, q in PL.items()}"; tool('fit.py', [WHAT], [(more, "PL['Snowman'] += [((x, 1.995, .78), 0, w + ' exhaust, further back') for x, w in ((.56, 'Left'), (-.56, 'Right'))]; " + more)] if WHAT == 'hero-buggy' else ())
        sys.path.insert(0, SRC_); import spots
        now = json.load(open(W_ + 'fit_%s.json' % WHAT)); L = json.load(open(ART_ + '/' + (spots.CARS[WHAT]['list'] or 'motorcycle/places.json')))['parts']
        for n in NEW_:
            NM = {'%s %d' % (m, i + 1): '%s: %s' % (m, q['name']) for m, p in L.items() for i, q in enumerate(p['places'])}; was = {q['name']: {NM.get(b, b) for b in q['blocked_by']} for q in L[n]['places']}
            for q in now['places'][n]: b = {'%s: %s' % (m, now['places'][m][int(i)]['name']) for m, i in (x.split('|') for x in q['blocked'])}; print('RESULT', NEW_[n], q['name'], q['at'], q['turn'], 'view %.2f chase %.2f' % (q['eye'], q['cam']), 'touches', q['bad'], 'blocks more than before:', sorted(b - was.get(q['name'], set())), flush=True)
            print('RESULT', NEW_[n], 'lost', sorted(set(was) - {q['name'] for q in now['places'][n]}))
