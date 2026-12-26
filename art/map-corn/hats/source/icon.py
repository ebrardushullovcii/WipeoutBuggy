"""The three icons, with the stage, light and sticker edge of art/icons: python hats/source/icon.py, from art/map-corn. They go to art/tank-hats/icons, where the game's import looks for hats."""
import os, sys
sys.path[:0] = ['hats/source', 'pieces/source']
from hats import *
import colorsys
from PIL import Image
HOME = os.path.abspath('..'); ICONS = HOME + '/icons/source'; RAW = os.path.abspath('pieces/work'); os.environ['DEV'] = 'CPU'; os.environ.setdefault('PX', '900')
C = {'__file__': ICONS + '/common.py', '__name__': 'common'}; exec(open(ICONS + '/common.py', encoding='utf8').read().replace("OUT=os.path.dirname(HERE)+'/work/raw'", "OUT=%r" % RAW), C)
F = {'__file__': ICONS + '/finish.py', '__name__': 'finish'}; exec(open(ICONS + '/finish.py', encoding='utf8').read(), F)
for name, file, az, lean, el in (('TinFoil', 'tin-foil', -14, 8, 10), ('HensNest', 'hens-nest', -18, 6, 14), ('HayBale', 'hay-bale', -10, 8, 16)):
    if sys.argv[1:] and file not in sys.argv[1:]: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); C['stage'](); me, _ = HATS[name]().mesh(county_paint()); paint_all(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.matrix_world = rot('Y', lean) @ rot('Z', az)
    C['snap'](file, C['view'](0, el), C['points']([o], 1)); F['finish'](Image.open('%s/%s.png' % (RAW, file)).convert('RGBA')).save('%s/tank-hats/icons/%s.png' % (HOME, file)); print('OUT', file, flush=True)
