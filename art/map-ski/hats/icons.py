"""The three icons: python icons.py -> ../../tank-hats/icons/ski-<name>.png, with the stage, light and sticker edge of art/icons, like the other nine."""
import os, sys
from math import radians
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(HERE + '/../..'); ICONS = ART + '/icons/source'; sys.dont_write_bytecode = True
import tempfile; RAW = tempfile.mkdtemp(); os.environ['DEV'] = 'CPU'; os.environ.setdefault('PX', '900')
C = {'__file__': ICONS + '/common.py', '__name__': 'common'}; exec(open(ICONS + '/common.py', encoding='utf8').read().replace("OUT=os.path.dirname(HERE)+'/work/raw'", "OUT=%r" % RAW), C)
F = {'__file__': ICONS + '/finish.py', '__name__': 'finish'}; exec(open(ICONS + '/finish.py', encoding='utf8').read(), F)
import bpy
from mathutils import Matrix
from PIL import Image
# how each hat is turned (round Z, then leaned over) and from how high it is seen
for name, file, (az, lean, el) in (('Hat_FonduePot', 'ski-fondue-pot', (-16, 8, 14)), ('Hat_SnowmanHead', 'ski-snowman-head', (-14, 8, 8)), ('Hat_SnowyPeak', 'ski-snowy-peak', (-8, 6, 12))):
    bpy.ops.wm.read_factory_settings(use_empty=True); C['stage']()
    with bpy.data.libraries.load(HERE + '/ski-hats.blend') as (a, b): b.meshes = [name + '_Mesh']
    o = bpy.data.objects.new(name, b.meshes[0]); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Rotation(radians(lean), 4, 'Y') @ Matrix.Rotation(radians(az), 4, 'Z')
    C['snap'](file, C['view'](0, el), C['points']([o], 1)); F['finish'](Image.open('%s/%s.png' % (RAW, file)).convert('RGBA')).save('%s/tank-hats/icons/%s.png' % (ART, file)); print('OUT', file, flush=True)
