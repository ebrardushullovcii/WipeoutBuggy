"""Large pictures of each animal alone on a plain backdrop: python closeups.py Vulture <folder> [samples] [size] [only these...]"""
import sys, importlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
import studio
# view, clip, frame, then where to look and how wide in metres. Without: the whole animal
SHOTS = dict(
    Vulture=dict(sits=('q', 'SitIdle', 0), face=((-28, 4), 'SitIdle', 0, (0, -.62, 1.42), 1.15), mask=((-24, 4), 'MaskOn', 48), flies=((40, 24), 'Fly', 9)),
    Heron=dict(stands=('q', 'StandIdle', 0), face=((-34, 4), 'StandIdle', 0, (-.06, -.48, 2.16), .95), reed=((-40, 4), 'ReedIdle', 40), flies=((-48, 14), 'Fly', 8)),
    Beaver=dict(stands=('q', 'GnawIdle', 0), face=((-22, 4), 'GnawIdle', 30, (0, -.26, 1.05), .98), slaps=((-66, 10), 'Slap', 31), runs=((34, 8), 'RunLoop', 3)),
    Tumbleweed=dict(rolls=((-72, 6), 'RollLoop', 12), face=((-22, 8), 'Peek', 22, (0, -.10, .88), 1.25), peeks=((-30, 10), 'Peek', 22)),
)
name, out, samples, size, *only = sys.argv[1], Path(sys.argv[2]), int((sys.argv + [48] * 2)[3]), int((sys.argv + [0, 1400])[4] if len(sys.argv) > 4 else 1400), *sys.argv[5:]
mod = importlib.import_module(name.lower())
bpy.ops.wm.open_mainfile(filepath=str(HERE.parent / (name + '.blend')))
s, rig = bpy.context.scene, bpy.data.objects[name]
studio.light(s, ground=mod.FLOOR)
for key, (view, clip, frame, *aim) in SHOTS[name].items():
    if only and key not in only:
        continue
    studio.pose(rig, clip, frame)
    if clip in ('Fly', 'FlyGlide') or (view[1] if isinstance(view, tuple) else 9) < 0:
        bpy.data.objects['Backdrop'].location.z = mod.FLOOR - 1.2
    else:
        bpy.data.objects['Backdrop'].location.z = mod.FLOOR
    studio.camera(s, view, 70, *(aim if aim else ()))
    studio.render(s, out / ('%s-%s.png' % (name.lower(), key)), size, size, samples)
