"""Pictures. blender -b -P shots.py -- lineup|desert|driver|chase|far|far-zoom [percent] [samples]      at the dam, with the dam crowd and the buggy. desert: the desert's four in the same spot. far: everybody 50 to 60 m away, from all sides, as the driver sees it. far-zoom: the same, three times closer
blender -b -P shots.py -- close small|kite|carrier|breaker [percent] [samples] [picture]      one enemy and its gear on a plain background
Map, buggy, driver, crowd and the desert's enemies come from the other folders, which are only read. The PNG goes to work. At 100 percent there is also a JPG under 400 KB in renders."""
import os, sys, random; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import borrow
OURS = os.path.dirname(HERE); ART = os.path.dirname(OURS); a = sys.argv[sys.argv.index('--') + 1:]; NAME = a.pop(0); which = a.pop(0) if NAME == 'close' else ''; PCT = int(a[0]) if a else 40; SPP = int(a[1]) if len(a) > 1 else 12; ONLY = a[2] if len(a) > 2 else None; DEST = OURS + '/work/'; os.makedirs(DEST, exist_ok=True)
CROWD = os.path.join(ART, 'surfers', 'crowd-dam', 'source'); FILES = dict(small='small-surfer', kite='kite-surfer', carrier='crowd-carrier', breaker='tower-breaker'); FOLDER = '-desert' if NAME == 'desert' else '-dam'
if NAME == 'close': sys.path.insert(0, os.path.join(ART, 'surfers', 'crowd', 'source')); from stage import *
else:       # the dam, its tank and its crowd, set up by the crowd's own shots.py
    t = open(os.path.join(CROWD, 'shots.py'), encoding='utf8').read(); t = t[t.index('from dam_stage'):t.index("if NAME in ('lineup', 'desert'):")]; car_ = open(os.path.join(CROWD, 'shots.py'), encoding='utf8').read(); car_ = car_[car_.index("    with bpy.data.libraries.load(os.path.join(ART, 'hero-buggy'"):car_.index('    cam = car.matrix_world')]
    FAR = [float(q) for q in os.getenv('FAR', '-126 30 -100').split()]; AT = dict(driver=(-84, 110, 2), chase=(-84, 110, 2), **{'far': FAR, 'far-zoom': FAR}).get(NAME, (-126, 30, -69)); keep = dict(PCT=PCT, SPP=SPP, DEST=DEST, NAME=NAME, AT=AT); i = t.index('a = sys.argv'); j = t.index('bpy.ops.wm.open_mainfile'); t = (t[:i] + 'globals().update(keep)\n' + t[j:]).replace("os.path.join(ART, 'map-dam', 'work', 'corner.blend')", "os.path.join(ART, 'map-dam', 'map-dam.blend')").replace("load('surfer-desert.blend', os.path.join(os.path.dirname(ROOT), 'crowd-desert')) if NAME == 'desert' else load()", 'load()')
    sys.path.insert(0, CROWD); exec(compile(t, 'dam crowd shots', 'exec'))
    for o in S.objects:     # the lake is empty and the king is not here yet
        if o.name.startswith(('Ultimate wave', 'Lake • jade', 'King stand-in')): o.hide_render = True
exec(compile(borrow.cut('shots', 'def small(name):', "if NAME == 'close':").replace("n + '-desert.blend'", "n + FOLDER + '.blend'").replace('os.path.join(OURS, n + FOLDER', "os.path.join(OURS if FOLDER == '-dam' else os.path.join(ART, 'more-enemies-desert'), n + FOLDER"), 'desert shots', 'exec'))


if NAME == 'close':
    # name, clip, frame, camera turn and height in degrees, middle, width in metres
    VIEWS = dict(small=[('', 'Run', 3, 25, 8, (0, 0, 1.08), 2.45), ('-back', 'Run', 3, 150, 14, (0, 0, 1.08), 2.45), ('-board', 'Run', 3, 35, 50, (.0, 0, 1.15), 1.6), ('-face', 'Run', 1, 24, 0, (0, -.05, .92), 1.0), ('-windsock', 'Run', 3, 70, 6, (0, -.15, 1.72), 1.3), ('-looks', '', 0, 0, 0, 0, 0)],
        kite=[('', 'Fly', 1, 28, 4, (0, .3, 2.75), 7.2), ('-moth', 'Fly', 1, 14, -8, (0, -.4, 4.45), 3.2), ('-below', 'Fly', 1, 0, -38, (0, .4, 3.3), 6.6), ('-above', 'Fly', 1, 155, 28, (0, .9, 3.2), 7.4), ('-surfer', 'Fly', 1, 30, 10, (0, 0, 1.45), 2.9), ('-undies', 'Fly', 1, 142, 8, (0, .3, 1.8), 2.2), ('-drawer', 'Fly', 1, 32, 36, (0, -.35, .3), 1.8)],
        carrier=[('', 'Shuffle', 1, 22, 6, (0, 0, 1.95), 5.2), ('-back', 'Shuffle', 1, 172, 8, (0, 0, 1.95), 5.2), ('-hat', 'Shuffle', 1, 18, 8, (0, -.3, 3.45), 1.9), ('-badge', 'Shuffle', 1, 30, 4, (.5, -.5, 1.95), 1.7), ('-clipboard', 'Shuffle', 1, 12, 10, (1.2, -.6, 1.25), 1.6)],
        breaker=[('', 'Idle', 1, 22, 6, (0, 0, 1.5), 4.1), ('-back', 'Idle', 1, 160, 10, (0, 0, 1.5), 4.1), ('-sign', 'Idle', 1, 8, 4, (0, -.3, 1.45), 1.8), ('-nightcap', 'Idle', 1, 195, 18, (0, 0, 2.5), 1.9), ('-pillow', 'Idle', 1, 20, 34, None, 1.5), ('-slippers', 'Idle', 1, 14, 16, (0, -.2, .35), 2.0)])[which]
    if ONLY: VIEWS = [v for v in VIEWS if v[0] == '-' + ONLY]
    exec(compile('if 1:\n' + borrow.cut('shots', '    bpy.ops.wm.read_factory_settings', "elif NAME in ('lineup'").replace("(.60, .44, .30, 1)", "(.40, .40, .24, 1)").replace("(.62, .52, .42, 1)", "(.50, .58, .60, 1)").replace("(0, 0, .80), 4.4", "(0, 0, 1.05), 5.0"), 'desert shots', 'exec'))
elif NAME in ('lineup', 'desert'):
    row = [('small', 'Run', 3, -6.9, -1.9, .10, '', 0), ('small', 'Run', 7, -6.0, -.3, .06, 'b', 0), ('kip', 'Idle', 1, -4.75, 0, .05, '', 0), ('breaker', 'Idle', 1, -2.0, .2, .02, '', 0), ('carrier', 'Shuffle', 1, 1.65, .5, -.04, '', 0), ('kite', 'Fly', 1, 5.1, 2.2, -.10, '', 2.2)]
    exec(compile('if 1:\n' + car_.replace('(x0, y0, sum(h) / 4)', '(*ground(16.6, -7.7).xy, sum(h) / 4)').replace('((1.05, 1), (1.05, -1), (-1.05, 1), (-1.05, -1))', '((15.55, -8.7), (15.55, -6.7), (17.65, -8.7), (17.65, -6.7))').replace('Matrix.Rotation(q0 + pi / 2', 'Matrix.Rotation(q0 - pi / 2 - .22'), 'crowd shots', 'exec'))
    for k, clip, f, x, back_, turn, look, up in row:
        w = ground(16 + back_, -x); w.z += up; put(frozen('kip', 0, clip, f) if k == 'kip' else still(k, clip, f, 0, look), w, face - turn)
    for o in S.objects:     # no grass in front of the small ones
        if o.name.startswith('Tuft') and (o.matrix_world.translation.xy - V((x0, y0))).length < 15.5: o.hide_render = True
    b = at(16, 0).z; e = V((x0, y0, b + 1.9)); final(DEST + NAME + '.png', e, V((x0, y0, b + 2.95)) + F * 16 - L * .45, 30.5, (1600, 860)); small(NAME)
else:
    exec(compile('if 1:\n' + car_, 'crowd shots', 'exec')); cam = car.matrix_world @ (V((.5, 7.4, 3.7)) if NAME == 'chase' else eye); r = random.Random(5); seat.hide_render = NAME != 'chase'
    def lod(d, steps): return sum(d > s for s in steps)
    if NAME in ('far', 'far-zoom'):       # who can you tell apart at 50 to 60 m? Front, side and back
        crowd = [(k, 12.6 - 3.15 * i, 51 + 7 * (i % 2), turn) for i, (k, turn) in enumerate((('breaker', 0), ('small', 0), ('carrier', pi), ('kite', 0), ('breaker', pi / 2), ('small', pi / 2), ('carrier', 0), ('kite', pi / 2), ('breaker', pi)))] + [(LOOKS[i % 6], 11 - 3.15 * i, 53 + 3.5 * (i % 2), r.uniform(-1, 1)) for i in range(8)]
        for k, l, f, turn in crowd:
            w = ground(f, l); d = (w - cam).length; w.z += 3 if k == 'kite' else 0
            put(frozen(k, lod(d, (12, 30, 60)), 'Run', 1 + r.randint(0, 17)) if k in LOOKS else still(k, dict(small='Run', kite='Fly', carrier='Shuffle', breaker='Run')[k], r.randint(1, 10), lod(d, (12, 30, 60)) if k == 'breaker' else lod(d, (18, 45))), w, face + turn)
        final(DEST + NAME + '.png', cam if NAME == 'far' else cam + F * 3 + V((0, 0, .8)), ground(54, 0) + V((0, 0, 2.6 if NAME == 'far-zoom' else 1.4)), 21 if NAME == 'far' else 63, (1600, 900)); small(NAME)
    else:
        big = [('breaker', 'Run', 8, 8.6, 2.5), ('carrier', 'Shuffle', 5, 11.5, -3.4), ('breaker', 'Run', 15, 23, -4.0), ('carrier', 'Shuffle', 12, 27, 3.6), ('kite', 'Fly', 1, 17, 1.2), ('kite', 'Fly', 19, 25, -4.5), ('kite', 'Fly', 28, 36, 3.5), ('breaker', 'Run', 3, 40, 4.4), ('carrier', 'Shuffle', 9, 43, -4.2)]; taken = [(l, f, 1.7) for k, _, _, f, l in big if k != 'kite']
        def spot(room, near, far):
            for _ in range(400):
                l, f = r.gauss(0, 3.0), r.uniform(near, far)
                if abs(l) < 6.6 and all((l - m) ** 2 + ((f - n) * .8) ** 2 > (room + q) ** 2 / 2.2 for m, n, q in taken): taken.append((l, f, room)); return l, f
        for k, clip, ph, f, l in big: w = ground(f, l); d = (w - cam).length; w.z += 3.0 if k == 'kite' else 0; put(still(k, clip, ph, lod(d, (12, 30, 60)) if k == 'breaker' else lod(d, (18, 45))), w, face + r.uniform(-.1, .1))
        for i in range(24):
            p = spot(.75, 5.2 if i < 5 else 9, 11 if i < 5 else 44)
            if p: w = ground(p[1], p[0]); d = (w - cam).length; put(still('small', 'Run', r.randint(1, 10), lod(d, (15, 40)), ('', 'b', 'c')[i % 3]), w, face + r.uniform(-.15, .15))
        for i in range(40):
            p = spot(1.05, 7.5, 46)
            if p: w = ground(p[1], p[0]); d = (w - cam).length; put(frozen(LOOKS[i % 6], lod(d, (12, 30, 60)), 'Run', 1 + r.randint(0, 17)), w, face + r.uniform(-.12, .12))
        final(DEST + NAME + '.png', cam, ground(16, 0) + V((0, 0, 1.6 if NAME == 'driver' else .3)), 21 if NAME == 'driver' else 27, (1600, 900)); small(NAME)
