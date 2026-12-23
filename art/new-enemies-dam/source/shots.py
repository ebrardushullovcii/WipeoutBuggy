"""Pictures in the third map: shots.py -- lineup|driver|chase|far [percent] [samples]
lineup: next to a surfer of the dam's crowd. driver and chase: a wave with special surfers from 14 to 60 metres. far: all of them in a row, 55 metres from the driver, enlarged.
It uses the scene of ../../surfers/crowd-dam/source/shots.py, so it needs what that needs: DAM=path names the finished map, DEV=CPU leaves the graphics card alone. PLACE=coast shows the coast's special surfers in the same spots, to compare.
The PNG goes to work. At 100 percent there is also a JPG under 400 KB in renders."""
import os, sys
HOME_ = os.path.dirname(os.path.abspath(__file__)); OURS = os.path.dirname(HOME_); CROWD = os.path.join(os.path.dirname(OURS), 'surfers', 'crowd-dam', 'source'); a = sys.argv[sys.argv.index('--') + 1:]; SHOT = a[0]; PLACE = os.getenv('PLACE', 'dam'); OUT = SHOT if PLACE == 'dam' else SHOT + '-' + PLACE; os.makedirs(OURS + '/work', exist_ok=True); os.makedirs(OURS + '/renders', exist_ok=True)
sys.path.insert(0, CROWD); a[0] = dict(far='driver').get(SHOT, SHOT); sys.argv = [sys.argv[0], '--'] + a; __file__ = os.path.join(CROWD, 'shots.py'); t = open(__file__, encoding='utf8').read()


def swap(old, new):
    global t; assert t.count(old) == 1, old; t = t.replace(old, new)
def specials():
    """How the finished figures stand in this scene."""
    global figure
    text = open(os.path.join(HOME_, 'cast.py'), encoding='utf8').read().replace('ROOT', 'OURS'); exec(compile(text, 'cast', 'exec'), globals())
def stand(who, clip, f, lod, w, turn):
    for m in figure(who, clip, f, lod, PLACE): put(m, w, turn)
CLIP = lambda k: 'Rubber_Run' if k == 'rubber' else 'Leader_March' if k == 'leader' else 'Run'
# who stands where: metres ahead, metres to the left
SPOTS = [('kip+1', 14, 2.6), ('june+2', 19, -3.0), ('rubber', 24, 1.2), ('bo+1', 30, -4.4), ('leader', 34, 3.4), ('luna+2', 40, -.6), ('coco+1', 45, 4.6), ('rubber', 48, -3.4), ('finn+2', 52, 1.8), ('leader', 56, -1.2), ('kip+1', 58, -5.0), ('bo+2', 60, 4.2)]
lod = lambda d: 0 if d < 12 else 1 if d < 30 else 2 if d < 60 else 3


swap("DEST = ROOT + ('/renders/' if PCT >= 100 else '/work/')", "DEST = OURS + '/work/'"); swap("exposure -= .3      # everybody stands in full sun here", "exposure -= .3; specials()")
swap("GROUND = S.objects['Dam • ground']", "GROUND = S.objects['Dam • ground']; [setattr(o, 'hide_render', True) for o in S.objects if o.name.startswith(('Lake • jade preview', 'Ultimate wave'))]      # the finished map opens with the lake still full, and this street is dry later on")
swap("for i, (k, f, turn) in enumerate(zip(('june', 'finn', 'coco', 'kip', 'bo', 'luna'), (12, 1, 30, 1, 44, 20), (.1, .06, .02, -.02, -.06, -.1))): put(frozen(k, 0, 'Idle', f), ground(15.5 + .4 - .25 * abs(i - 2.5), -((i - 2.5) * 1.78 - .15)), face + turn)",
     "for k, x, f, clip, fr, turn in (('kip', -5.1, 15.6, 'Idle', 1, .10), ('june+1', -3.1, 15.3, 'Run', 6, .22), ('luna+2', -1.0, 15.2, 'Run', 12, .12), ('rubber', 1.35, 15.2, 'Rubber_Run', 8, .05), ('leader', 4.3, 15.6, 'Leader_March', 8, -.18)): stand(k, clip, fr, 0, ground(f, -x), face + turn)")
swap("F * 15.5; final(DEST + NAME + '.png', e, t, 49.5", "F * 15.5 + V((0, 0, .45)); final(DEST + OUT + '.png', e, t, 45")
swap("cam = car.matrix_world @", "specials(); cam = car.matrix_world @")
swap("if abs(l) < 7.5 and all(", "if abs(l) < 7.5 and all((l - m) ** 2 + ((f - n) * .8) ** 2 > 1.7 ** 2 for _k, n, m in SPOTS) and all(")
swap("5.5 + r.uniform(0, 42)", "5.5 + r.uniform(0, 58)")
swap("    final(DEST + NAME + '.png', cam,", "    for i, (k, f, l) in enumerate(SPOTS): w = ground(f, l); stand(k, CLIP(k), 1 + (i * 5) % 18, lod((w - cam).length), w, face)\n    final(DEST + OUT + '.png', cam,")
if SHOT == 'far':
    SPOTS = [(k, 55, 6.3 - i * 2.1) for i, k in enumerate(('kip', 'june+1', 'luna+2', 'rubber', 'bo', 'leader', 'finn'))]; swap("for i in range(100):", "for i in range(0):"); swap("ground(16, 0) + V((0, 0, 1.0 if NAME == 'driver' else -.3)), 21 if NAME == 'driver' else 27", "ground(55, 0) + V((0, 0, 1.4)), 100")
exec(compile(t, 'crowd shots', 'exec'))
if PCT >= 100:
    q = bpy.context.scene; s = q.render.image_settings; s.file_format = 'JPEG'; i = bpy.data.images.load(DEST + OUT + '.png'); v = q.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0; path = OURS + '/renders/' + OUT + '.jpg'
    for k in range(94, 40, -4):
        s.quality = k; i.save_render(path)
        if os.path.getsize(path) < 395000: break
    print('JPG', path, k, os.path.getsize(path) // 1000, 'KB')
