"""The moves as a short film, 15 pictures a second: python film.py cheese|barry|wave [px] [samples]  -> work/film-<name>/0001.jpg, then ffmpeg -framerate 15 -i work/film-cheese/%04d.jpg -pix_fmt yuv420p work/cheese.mp4"""
from look import *

SHOW = {'cheese': ('Big Cheese', [('Cheese_Peek', 1, 60), ('Cheese_Come', 1, 61), ('Cheese_Watch', 1, 97), ('Cheese_Ooh', 1, 46), ('Cheese_Score', 1, 46), ('Cheese_Laugh', 1, 76), ('Cheese_Wait', 1, 80)], (0, 0, 15.6), 50, 8, 3, 1.4, -6),
        'barry': ('Barry Barometer', [('Barry_Idle', 1, 40), ('Barry_Puff', 1, 91), ('Barry_Hold', 1, 60), ('Barry_Pop', 1, 76), ('Barry_Idle', 1, 20)], (0, 0, 4.3), 10, 16, 4, 1.1, 0), 'wave': ('Storm Wave', [('Wave_Run', 1, 49), ('Wave_Run', 1, 49), ('Wave_Break', 1, 41)], (0, -4, 2), 48, 28, 14, 2, -.02)}
name = sys.argv[1]; px = int(sys.argv[2]) if len(sys.argv) > 2 else 640; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 6; piece, parts, target, view, az, el, aspect, ground = SHOW[name]
bpy.ops.wm.open_mainfile(filepath=ROOT + '/storm-tide.blend'); s = bpy.context.scene; rig = bpy.data.objects[piece].parent; rig.location = (0, 0, 0)
for o in s.objects: o.hide_render = not (o.parent == rig and not (o.name.startswith('Score') and o.name != 'Score 8'))
stage(target, view, az, el, px, aspect, spp, ground=ground); s.render.resolution_y -= s.render.resolution_y % 2; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90; s.render.use_persistent_data = False; k = 0
for c, a, b in parts:
    for f in range(a, b, 2): k += 1; play(rig, c, f); s.render.filepath = ROOT + '/work/film-%s/%04d.jpg' % (name, k); bpy.ops.render.render(write_still=True)
print('OUT', k, 'pictures')
