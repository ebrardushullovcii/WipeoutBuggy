"""The sticker for the F1 menu and the guide, in the light and with the outline of all other icons: python icon.py   ->   ../../icons/dustin.png"""
import os, sys; os.environ.setdefault('QUIET', '1')
from look import *
ICONS = os.path.join(ART, 'icons', 'source')
g = dict(__name__='x', __file__=os.path.join(ICONS, 'common.py')); exec(open(g['__file__']).read(), g); g['begin'](); g['stage']()      # empties the file, so Dustin comes after it
s = bpy.context.scene; s.cycles.device = 'CPU'
with bpy.data.libraries.load(os.path.join(HOME, 'dustin.blend')) as (a, b): b.objects = a.objects
O = {o.name: o for o in b.objects}
for o in O.values(): s.collection.objects.link(o); o.hide_set(False)
play(O, 'Dustin_Idle', 12); g['OUT'] = OUT; g['snap']('icon', g['view'](34, 9), g['points']([O['Dustin_LOD0']]), 1.06, None)
sys.path.insert(0, ICONS); import finish; from PIL import Image
finish.finish(Image.open(OUT + '/icon.png').convert('RGBA')).save(os.path.join(HOME, '..', 'icons', 'dustin.png'), optimize=True); print('RESULT icon')
