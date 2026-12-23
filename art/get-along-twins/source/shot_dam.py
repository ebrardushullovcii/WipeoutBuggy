"""The twins on the third map, where they show up first, next to finished surfers of the dam.  python shot_dam.py -- [percent] [samples]
Uses the scene of ../../surfers/crowd-dam/source/shots.py. All files are only read. The PNG goes to work, at 100 percent there is also a JPG under 400 KB in renders."""
import os, sys
MINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ART_ = os.path.dirname(MINE); a = sys.argv[sys.argv.index('--') + 1:]; sys.argv = [sys.argv[0], '--', 'lineup', *(a or ['40', '12'])]
os.environ.setdefault('DAM', ART_ + '/map-dam/map-dam.blend'); os.environ['DEV'] = 'CPU'
__file__ = ART_ + '/surfers/crowd-dam/source/shots.py'; t = open(__file__, encoding='utf8').read(); exec(compile(t[:t.index("if NAME in ('lineup', 'desert'):")], 'shots', 'exec'))
for o in S.objects:
    if o.name.startswith(('Lake • jade preview', 'Ultimate wave')): o.hide_render = True      # the lake is dry later on
def other(file, clip, f, want):
    """Frozen figures from a finished file: (mesh name, how far to the side)."""
    with bpy.data.libraries.load(file) as (x, y): y.objects = [n for n in x.objects if n in [k for k, _ in want] or n in ('surfer-crowd', 'surfer-dam', 'surfer-desert')]; y.actions = [n for n in x.actions if n.split('_L')[0].split('_R')[0] in clip or n in clip]
    arm_ = next(o for o in y.objects if o.type == 'ARMATURE'); [S.collection.objects.link(o) for o in y.objects]; out = []
    for (n, x_), c in zip(want, clip):
        o = next(q for q in y.objects if q.name.split('.')[0] == n); act = next(q for q in y.actions if q.name.split('.')[0] == c); arm_.animation_data_create(); arm_.animation_data.use_nla = False; arm_.animation_data.action = act; arm_.animation_data.action_slot = act.slots[0]; S.frame_set(f); bpy.context.view_layer.update(); m = freeze(o); m.transform(Matrix.Translation((x_, 0, 0))); out.append(m)
    for o in y.objects: o.hide_render = True
    return out
def stand(ms, f, l, turn=0, k=1.1):
    for m in ms: o = put(m, ground(f, l), face + turn); o.scale = (k, k, k)
def mine(clip, f): return other(MINE + '/twins-dam.blend', (clip + '_L', clip + '_R'), f, (('twin-left_LOD0', .5), ('twin-right_LOD0', -.5)))
S.view_settings.exposure -= .3
stand(mine('Twin_Run', 9), 11.2, .25, .10)
stand(other(ART_ + '/new-enemies-dam/rubber-dam.blend', ('Rubber_Run',), 8, (('surfer-rubber_LOD0', 0),)), 12.6, -3.3, -.12)
for k, f, l, fr, tw in (('kip', 12.4, 3.5, 7, .2), ('bo', 14.8, 1.9, 3, .05), ('june', 15.4, -1.3, 12, -.05), ('luna', 16.5, 4.6, 16, .1), ('coco', 17.6, .3, 9, 0), ('finn', 18.2, -3.9, 5, -.1), ('kip', 20.0, 2.6, 14, .05), ('luna', 20.6, -1.9, 2, 0)): stand([frozen(k, 0, 'Run', fr)], f, l, tw, 1)
b = at(11.2, 0).z; e = V((x0, y0, 0)) + F * 3.2 + L * .5; e.z = b + 1.75; g = V((x0, y0, 0)) + F * 12 - L * .05; g.z = b + 1.42; final(MINE + '/work/dam.png', e, g, 40, (1600, 1000))
if PCT >= 100:
    s = S.render.image_settings; s.file_format = 'JPEG'; i = bpy.data.images.load(MINE + '/work/dam.png'); v = S.view_settings; v.view_transform = 'Standard'; v.look = 'None'; v.exposure = 0; path = MINE + '/renders/dam.jpg'
    for k in range(94, 40, -4):
        s.quality = k; i.save_render(path)
        if os.path.getsize(path) < 395000: break
    print('JPG', path, k, os.path.getsize(path) // 1000, 'KB')
