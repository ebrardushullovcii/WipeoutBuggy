"""The sticker: his grin, his eyes, his huge claw and the hut, with the light and the edge of art/icons: python icon.py -> ../icon.png"""
import os
import sys

MINE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(MINE)
ICONS = os.path.join(os.path.dirname(HOME), 'icons', 'source')
sys.path.insert(0, MINE)
sys.dont_write_bytecode = True
from finished import tower  # noqa: E402

os.makedirs(MINE + '/work', exist_ok=True)
stage_ = {'__name__': 'common', '__file__': ICONS + '/common.py'}
exec(compile(open(ICONS + '/common.py', encoding='utf8').read(), 'common.py', 'exec'), stage_)
globals().update({k: v for k, v in stage_.items() if not k.startswith('__')})
stage_['OUT'] = MINE + '/work'
begin()
stage()
s = bpy.context.scene
legs = ('HC_Thigh', 'HC_Shin', 'HC_Foot', 'HC_Clipboard', 'HC_UpArm_R', 'HC_Forearm_R', 'HC_Claw_R', 'HC_Finger_R', 'HC_Plate', 'HC_Doorbell')
P, show = tower(s, 0, 0, 'idle:0')
turn = lambda *a: Euler([radians(x) for x in a]).to_quaternion()
P['HC_Eye_L'].rotation_quaternion = turn(0, 0, -14)
P['HC_Eye_R'].rotation_quaternion = turn(0, 0, -14)
P['HC_Stalk_L'].rotation_quaternion = turn(4, 3, 0)
P['HC_Stalk_R'].rotation_quaternion = turn(4, -8, 0)
P['HC_UpArm_L'].location = P['HC_UpArm_L'].location + V((-.15, -.3, -.5))
P['HC_Lid_L'].rotation_quaternion = turn(16, 0, 0)
P['HC_Brow_L'].location.z += .25
P['HC_Hut'].scale = (1.05, 1, .92)
for n, o in P.items():
    if n.startswith(legs): o.hide_render = True
bpy.context.view_layer.update()
snap('icon', view(-14, 3), points([o for n, o in show.items() if not n.startswith(legs) and not n.startswith('HC_Hut')], 4), pad=1.12)

sys.path.insert(0, ICONS)
from finish import finish  # noqa: E402
from PIL import Image  # noqa: E402
sticker = finish(Image.open(MINE + '/work/icon.png').convert('RGBA'))
sticker.save(HOME + '/icon.png')
sticker.resize((58, 58), Image.LANCZOS).save(MINE + '/work/icon58.png')
print('OUT icon', sticker.size)
