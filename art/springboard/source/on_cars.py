"""The springboard on one car with six weapons around it: python on_cars.py <car> <clip:frame> <item or -> <azimuth> <height> <distance> <pixels> <part> ... -> work/on-<car>-<clip>.png

Uses the picture script of car-places, which puts the weapons where the game would. azimuth 0 looks from behind, 90 from the right side, where the springboard is.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); HOME_ = os.path.dirname(HERE); ART_ = os.path.dirname(HOME_)
car, moment, item, az, el, dist, px = sys.argv[1:8]
clip_, frame_ = moment.split(':')
PLACE = json.load(open(HOME_ + '/places.json'))['cars'][car]
text = open(ART_ + '/car-places/source/show.py', encoding='utf8').read()


def swap(old, new):
    global text
    assert old in text, old
    text = text.replace(old, new)


def add_springboard():
    """The board in this moment, its bars, and the item in its small size."""
    M = Matrix.Translation(PLACE['at']) @ Matrix.Scale(PLACE['scale'], 4)
    o = {x.name: x for x in bring('springboard/springboard.blend')}
    rig = o['Springboard_Rig']
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip_
    S.frame_set(int(frame_)); bpy.context.view_layer.update()
    freeze([o['Springboard_Mesh']], M)
    freeze([o[PLACE['bars']]], M @ Matrix.Diagonal((PLACE['bars_scale_x'], 1, 1, 1)))
    if item == 'grandpa':
        seat = M @ o['Item_Spot'].matrix_world
        g = {x.name: x for x in bring('road-items/grandpas-nap.blend')}
        him = g['Grandpa_Mesh'].find_armature()
        for t in him.animation_data.nla_tracks: t.mute = t.name != 'Grandpa_Sleep'
        S.frame_set(38); bpy.context.view_layer.update()
        root = him.parent or him
        freeze([g[n] for n in ('Grandpa_Mesh', 'Grandpa_Chair', 'Grandpa_Parasol', 'Grandpa_Paper')], seat @ Matrix.Scale(.25, 4) @ root.matrix_world.inverted())


swap("for x in list(D.objects):x.hide_render=True\n", "add_springboard()\nfor x in list(D.objects):x.hide_render=True\n")
swap("S.render.resolution_x=900;S.render.resolution_y=675", "S.render.resolution_x=int(px);S.render.resolution_y=int(px)*3//4")
text = text[:text.index("bpy.ops.wm.save_as_mainfile(")]
sys.argv = ['x', '--', car, str(-float(az)), el, dist, *sys.argv[8:]]
__file__ = ART_ + '/car-places/source/show.py'
exec(text)
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = int(os.getenv('SPP', '16')); S.cycles.use_denoising = True; S.cycles.denoiser = 'OPENIMAGEDENOISE'; S.cycles.max_bounces = 4
S.render.resolution_percentage = 100; S.render.image_settings.file_format = 'PNG'
os.makedirs(HOME_ + '/work', exist_ok=True)
S.render.filepath = HOME_ + '/work/on-%s-%s.png' % (car, clip_)
S.camera.location += V((-.8, 1.2, -.5))                 # look at the springboard, not at the middle of the car
bpy.ops.render.render(write_still=True); print('OUT', S.render.filepath)
