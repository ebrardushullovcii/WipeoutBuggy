"""The sticker: her face, her bun and her spines, with a small one in a nightcap, in the light and the edge of art/icons: python icon.py -> ../icon.png"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import finished                                                            # noqa: E402
HOME = finished.HOME
ICONS = os.path.join(finished.ART, 'icons', 'source')
os.makedirs(HOME + '/work', exist_ok=True)

stage_ = {'__name__': 'common', '__file__': ICONS + '/common.py'}
exec(compile(open(ICONS + '/common.py', encoding='utf8').read(), 'common.py', 'exec'), stage_)
globals().update({k: v for k, v in stage_.items() if not k.startswith('__')})
stage_['OUT'] = HOME + '/work'
begin()
stage()
s = bpy.context.scene
o = finished.bring(s, HOME + '/urchin-tower.blend', lambda n: '_Col_' not in n and '_LOD' not in n)
show = finished.pose(o, (0, 0), 'oops', .44)
o['AO_Body'].rotation_quaternion = (1, 0, 0, 0)
keep = [n for n in show if n.startswith(('AO_Body', 'AO_Eye', 'AO_Lid', 'AO_Brow', 'AO_Glasses', 'AO_Mouth', 'AO_Bun', 'AO_Spines', 'AO_UpArm', 'AO_Arm')) and n != 'AO_Spines_Limp']
for n, q in o.items(): q.hide_render = n not in keep
bpy.context.view_layer.update()
c = finished.bring(s, HOME + '/urchins.blend', lambda n: n in ('Urchin', 'Urchin_Small'))
finished.play(c['Urchin'], 'Urchin_Stepped')
s.frame_set(15)
c['Urchin'].location, c['Urchin'].scale = (2.3, -6.0, 1.35), (4.4,) * 3
c['Urchin_Small'].hide_render = False
bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
child = bpy.data.objects.new('child', bpy.data.meshes.new_from_object(c['Urchin_Small'].evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg))
s.collection.objects.link(child)
child.matrix_world = c['Urchin'].matrix_world
for q in c.values(): bpy.data.objects.remove(q)
bpy.context.view_layer.update()
snap('icon', view(6, 4), points([o[n] for n in keep] + [child], 4), pad=1.06)

sys.path.insert(0, ICONS)
from finish import finish                                                  # noqa: E402
from PIL import Image                                                      # noqa: E402
sticker = finish(Image.open(HOME + '/work/icon.png').convert('RGBA'))
sticker.save(HOME + '/icon.png')
sticker.resize((58, 58), Image.LANCZOS).save(HOME + '/work/icon58.png')
print('OUT icon')
