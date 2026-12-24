"""A short film of the loops, for a look at the movement: python film.py <first> <last> [px]   -> work/film/0001.jpg ... Then ffmpeg joins them, see the README."""
from look import *

a, b = int(sys.argv[1]), int(sys.argv[2]); px = int(sys.argv[3]) if len(sys.argv) > 3 else 960
bpy.ops.wm.open_mainfile(filepath=ROOT + '/breaking-wave.blend'); s = bpy.context.scene; O = s.objects; R = {n: O[n].parent for n in ('Foam Roll 1', 'Foam Roll 2', 'Foam Roll 3', 'Soap Surfer')}
for o in O: o.hide_render = o.name not in R
for i, (n, r) in enumerate(R.items()): r.location = ((i - 1) * 24, 0, 0)
stage((0, -3, 6.2), 42, 24, 9, px, 16 / 9, 8); s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 93; os.makedirs(ROOT + '/work/film', exist_ok=True); ride = R['Soap Surfer']; act = {n: next(q.name for q in r.animation_data.nla_tracks) for n, r in R.items()}
for r in R.values(): r.animation_data.action = bpy.data.actions[act[next(n for n, q in R.items() if q == r)]]; r.animation_data.action_slot = r.animation_data.action.slots[0]
for c in bpy.data.actions[act['Soap Surfer']].layers[0].strips[0].channelbags[0].fcurves:       # the fish's loop is 60 frames: stretched to 72 here, so the film closes
    for k in c.keyframe_points: k.co_ui.x = 1 + (k.co.x - 1) * 1.2
    c.update()
for f in range(a, b + 1):
    s.frame_set(f); bpy.context.view_layer.update(); roll2 = R['Foam Roll 2']; ride.matrix_world = Matrix.Translation(V((0, 0, .5))) @ roll2.matrix_world @ roll2.pose.bones['ride_2'].matrix; bpy.context.view_layer.update(); s.render.filepath = ROOT + '/work/film/%04d.jpg' % f; bpy.ops.render.render(write_still=True)
print('FILM', a, b)
