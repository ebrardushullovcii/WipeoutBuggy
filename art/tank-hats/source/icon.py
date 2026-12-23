"""The nine icons: python icon.py [name ...] -> ../icons/<name>.png, with the stage, light and sticker edge of art/icons. Hats are things, so they have no eyes."""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); ICONS = os.path.normpath(HERE + '/../../icons/source'); WANT = sys.argv[1:]; sys.dont_write_bytecode = True
H = {'__file__': HERE + '/kit.py', '__name__': 'hats'}
for f in ('kit', 'hats'): exec(open(HERE + '/%s.py' % f, encoding='utf8').read(), H)
RAW = HOME + '/work/raw'; os.makedirs(RAW, exist_ok=True); os.makedirs(HOME + '/icons', exist_ok=True); os.environ['DEV'] = 'CPU'; os.environ.setdefault('PX', '900')
C = {'__file__': ICONS + '/common.py', '__name__': 'common'}
exec(open(ICONS + '/common.py', encoding='utf8').read().replace("OUT=os.path.dirname(HERE)+'/work/raw'", "OUT=%r" % RAW), C)
F = {'__file__': ICONS + '/finish.py', '__name__': 'finish'}; exec(open(ICONS + '/finish.py', encoding='utf8').read(), F)
import bpy
from mathutils import Matrix, Vector as V
from math import radians
from PIL import Image
# how each hat is turned (round Z, then leaned over) and from how high it is seen
VIEW = {'SunHat': (-32, 14, 24), 'IceCreamCone': (-34, 10, 8), 'MoonCheese': (-34, 8, 14), 'CowboyHat': (-24, 12, 16), 'Cactus': (-62, 6, 12), 'SharkFin': (-62, 8, 14), 'HardHat': (-14, 10, 14), 'ShowerCap': (-16, 10, 8), 'Crown': (0, 12, 22)}
for name in WANT or VIEW:
    bpy.ops.wm.read_factory_settings(use_empty=True); C['stage'](); az, lean, el = VIEW[name]
    o = bpy.data.objects.new(name, H['mesh_of'](name)); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Rotation(radians(lean), 4, 'Y') @ Matrix.Rotation(radians(az), 4, 'Z')
    file = re.sub(r'(?<!^)([A-Z])', r'-\1', name).lower(); C['snap'](file, C['view'](0, el), C['points']([o], 1)); F['finish'](Image.open('%s/%s.png' % (RAW, file)).convert('RGBA')).save('%s/icons/%s.png' % (HOME, file)); print('OUT', file, flush=True)
f = sorted(x for x in os.listdir(HOME + '/icons') if x.endswith('.png')); s = Image.new('RGB', (300 * 9, 380), '#0d8f8a')
for i, x in enumerate(f):
    k = Image.open(HOME + '/icons/' + x); a = k.resize((280, 280), Image.LANCZOS); s.paste(a, (i * 300 + 10, 10), a); a = k.resize((58, 58), Image.LANCZOS); s.paste(a, (i * 300 + 60, 305), a); g = a.convert('LA').convert('RGBA'); s.paste(g, (i * 300 + 180, 305), g)
s.save(HOME + '/work/icons.png')
