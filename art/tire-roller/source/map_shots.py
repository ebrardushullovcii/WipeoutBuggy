"""Him on the second and third map, with that map's own surfers: map_shots.py -- <desert|dam> [percent] [samples]
Uses the scene of ../../surfers/crowd-desert or crowd-dam/source/shots.py and changes nothing there. DEV=CPU leaves the graphics card alone, DAM=path names the finished dam map if it's somewhere else."""
import os, sys
OWN = os.path.dirname(os.path.abspath(__file__)); OURS = os.path.dirname(OWN); a = sys.argv[sys.argv.index('--') + 1:]; MAP = a[0]; HOME = os.path.dirname(OURS); CROWD = os.path.join(HOME, 'surfers', 'crowd-' + MAP, 'source'); [os.makedirs(OURS + d, exist_ok=True) for d in ('/work', '/renders')]; sys.dont_write_bytecode = True
if MAP == 'dam': os.environ.setdefault('DAM', os.path.join(HOME, 'map-dam', 'map-dam.blend'))
sys.path.insert(0, CROWD); a[0] = 'lineup'; sys.argv = [sys.argv[0], '--'] + a; __file__ = os.path.join(CROWD, 'shots.py'); t = open(__file__, encoding='utf8').read()
def swap(old, new):
    global t; assert t.count(old) == 1, old; t = t.replace(old, new)
swap("DEST = ROOT + ('/renders/' if PCT >= 100 else '/work/')", "DEST = OURS + '/work/'; exec(open(os.path.join(OWN, 'cast.py'), encoding='utf8').read(), globals())")
if MAP == 'dam': swap("GROUND = S.objects['Dam • ground']", "GROUND = S.objects['Dam • ground']; [setattr(o, 'hide_render', True) for o in S.objects if o.name.startswith(('Lake • jade preview', 'Ultimate wave'))]      # the finished map opens with the lake still full, and this street is dry later on")
i = t.index("    for i, (k, f, turn) in enumerate(zip(('june'"); j = t.index("\nelse:", i)
t = t[:i] + """    S.cycles.denoiser = 'OPENIMAGEDENOISE'
    # who, metres to the right, metres ahead, clip, frame, turn
    WHO = [('roller', -.55, 8.8, 'Tire_Roll', 1, -.95), ('rubber', 2.0, 11.6, 'Rubber_Run', 8, .02), ('kip', -3.3, 11.0, 'Run', 6, .10), ('june', 3.7, 10.6, 'Run', 12, -.05), ('finn', .75, 13.4, 'Run', 3, .0), ('luna', 5.0, 13.6, 'Run', 9, -.1), ('coco', -2.2, 14.2, 'Run', 15, .05), ('bo', 2.6, 15.4, 'Run', 5, .0), ('kip', -4.8, 15.0, 'Run', 14, .1), ('finn', 4.2, 17.4, 'Run', 8, -.1), ('luna', -.6, 17.2, 'Run', 2, .05), ('june', -3.0, 18.4, 'Run', 11, .08), ('coco', 1.4, 19.2, 'Run', 7, 0), ('bo', -5.6, 19.4, 'Run', 4, .1), ('kip', 5.8, 20.4, 'Run', 10, -.1)]
    for k, x, f, clip, fr, turn in WHO:
        for m in figure(k, MAP, clip, fr, 0 if f < 14 else 1): put(m, ground(f, -x), face + turn)
    b = ground(9, 0).z; e = V((x0, y0, 0)) + F * 1.6; e.z = b + 1.45; q = V((x0, y0, b + 1.50)) + F * 10; final(DEST + 'on-the-map-' + MAP + '.png', e, q, 33, (1600, 1000))""" + t[j:]
swap("gpu(S, SPP)", "gpu(S, SPP); S.cycles.denoiser = 'OPENIMAGEDENOISE'")
exec(compile(t, 'crowd shots', 'exec'))
if PCT >= 100: jpg('on-the-map-' + MAP)
