"""The three icons, with the stage, light and sticker edge of art/icons, like those of the first nine: python icon.py -> art/tank-hats/icons, where the game's import looks for them."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(HERE + '/../../..'); ICONS = ART + '/icons/source'; RAW = HERE + '/../work/raw'; os.makedirs(RAW, exist_ok=True); os.environ['DEV'] = 'CPU'; os.environ.setdefault('PX', '700')
C = {'__file__': ICONS + '/common.py', '__name__': 'common'}; exec(open(ICONS + '/common.py', encoding='utf8').read().replace("OUT=os.path.dirname(HERE)+'/work/raw'", "OUT=%r" % RAW), C)
F = {'__file__': ICONS + '/finish.py', '__name__': 'finish'}; exec(open(ICONS + '/finish.py', encoding='utf8').read(), F)
import bpy
from math import radians
from mathutils import Matrix
from PIL import Image
VIEW = {'moon-boot': ('Hat_MoonBoot', 62, 8, 24), 'tinfoil-hat': ('Hat_TinfoilHat', -14, 7, 10), 'fish-bowl': ('Hat_FishBowl', 16, 5, 10)}      # turned, leaned over, and seen from how high
for file in sys.argv[1:] or VIEW:
    n, az, lean, el = VIEW[file]; bpy.ops.wm.read_factory_settings(use_empty=True); C['stage']()
    with bpy.data.libraries.load(HERE + '/../moon-hats.blend') as (x, y): y.objects = [n]
    o = y.objects[0]; o.parent = None; o.modifiers.clear(); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Rotation(radians(lean), 4, 'Y') @ Matrix.Rotation(radians(az), 4, 'Z')
    C['snap'](file, C['view'](0, el), C['points']([o], 1)); F['finish'](Image.open('%s/%s.png' % (RAW, file)).convert('RGBA')).save('%s/tank-hats/icons/%s.png' % (ART, file)); print('OUT', file, flush=True)
