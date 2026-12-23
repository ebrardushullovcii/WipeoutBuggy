"""The sticker: Norbert, very sure of himself, with the light and the edge of art/icons: python icon.py -> ../icon.png"""
import os
import sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICONS = os.path.join(os.path.dirname(HOME), 'icons', 'source')
sys.path.insert(0, HOME + '/source'); sys.dont_write_bytecode = True
os.makedirs(HOME + '/work', exist_ok=True)
import bpy                                                                           # noqa: E402
import pose                                                                          # noqa: E402

stage_ = {'__name__': 'common', '__file__': ICONS + '/common.py'}
exec(compile(open(ICONS + '/common.py', encoding='utf8').read(), 'common.py', 'exec'), stage_)
globals().update({k: v for k, v in stage_.items() if not k.startswith('__')})
stage_['OUT'] = HOME + '/work'
begin()
stage()
s = bpy.context.scene
place = pose.matrices(0, 0, 'Point', .24, 14)
WANT = [n for n in place if n.startswith('NB_') and n not in ('NB_Base', 'NB_Grass', 'NB_Bucket', 'NB_Map', 'NB_Cord_L', 'NB_Cord_R', 'NB_Umbrella') and 'Arrow' not in n]
with bpy.data.libraries.load(HOME + '/signpost-tower.blend') as (there, here): here.objects = list(WANT)
tusk = place['NB_Tusk'].copy()
for n, o in zip(WANT, here.objects):
    s.collection.objects.link(o); o.parent = None; o.hide_render = o.hide_viewport = False
    m = place[n]
    if n == 'NB_Tusk': m = m @ Matrix.Diagonal((1.25, 1.25, .40, 1))                 # a short tusk, so that his face stays big
    if n == 'NB_Big': m = Matrix.Translation((-.9, -.4, .05)) @ m @ Matrix.Diagonal((.80, 1.2, 1.12, 1))
    o.matrix_world = m
bpy.context.view_layer.update()
heads = [o for n, o in zip(WANT, here.objects) if n not in ('NB_Body', 'NB_Fin_L', 'NB_Arm_L')]
snap('icon', view(-9, 3), points(heads, 4), crop=(0, .0, 1, 1))

sys.path.insert(0, ICONS)
from finish import finish, soften                                                           # noqa: E402
from PIL import Image                                                               # noqa: E402

im = Image.open(HOME + '/work/icon.png').convert('RGBA')
sticker = finish(soften(im))
sticker.save(HOME + '/icon.png')
sticker.resize((58, 58), Image.LANCZOS).save(HOME + '/work/icon58.png')
print('OUT icon', sticker.size)
