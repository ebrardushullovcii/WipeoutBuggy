"""The sticker for menus, with the stage and the finish of art/icons, which are only read: ./run.sh icon.py -> ../../icons/stretch-limo.png"""
import os, sys
MINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); I = os.path.dirname(MINE) + '/icons/source'; sys.path[:] = [p for p in sys.path if os.path.abspath(p or '.') != MINE + '/source']; sys.dont_write_bytecode = True; sys.argv = [sys.argv[0], '--']
os.environ.setdefault('SPP', '48'); __file__ = I + '/common.py'; t = open(__file__, encoding='utf8').read(); mark = "OUT=os.path.dirname(HERE)+'/work/raw'"; assert mark in t; exec(compile(t.replace(mark, 'OUT=%r' % (MINE + '/work/raw')), 'common.py', 'exec'))
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
with bpy.data.libraries.load(MINE + '/stretch-limo.blend') as (a, b): b.objects = [n for n in a.objects if 'LOD' not in n and not n.startswith('Spot_')]
for o in b.objects: s.collection.objects.link(o)
bpy.context.view_layer.update(); obs = [o for o in b.objects if o.type == 'MESH']; stage(); s.cycles.device = 'CPU'; s.cycles.denoiser = 'OPENIMAGEDENOISE'; snap('stretch-limo', view(40, 15), points(obs))
g = {'__name__': 'finish', '__file__': I + '/finish.py'}; exec(compile(open(I + '/finish.py', encoding='utf8').read(), 'finish.py', 'exec'), g); im = g['Image'].open(MINE + '/work/raw/stretch-limo.png').convert('RGBA'); g['finish'](im).save(os.path.dirname(I) + '/stretch-limo.png'); print('RESULT icon')
