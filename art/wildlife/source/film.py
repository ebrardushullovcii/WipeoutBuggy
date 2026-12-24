"""A short film of one animal, its clips in the order the game would play them. Needs ffmpeg.

  python film.py Heron out.mp4 [size] [samples] [every n-th frame]"""
import sys, importlib, subprocess, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
import studio
name, out = sys.argv[1:3]
size, samples, step = [int(x) for x in sys.argv[3:]] + [540, 5, 1][len(sys.argv) - 3:]
mod = importlib.import_module(name.lower())
bpy.ops.wm.open_mainfile(filepath=str(HERE.parent / (name + '.blend')))
s, rig = bpy.context.scene, bpy.data.objects[name]
studio.light(s, ground=mod.FLOOR)
# clip, first frame, last frame, and how high the animal is at the start and at the end
PLAY = dict(
    Vulture=[('SitIdle', 90, 180, 0, 0), ('MaskOn', 0, 54, 0, 0), ('TakeOff', 0, 30, 0, 1.0), ('Fly', 0, 30, 1.0, 1.1), ('Fly', 0, 30, 1.1, .8), ('Land', 0, 42, .8, 0)],
    Heron=[('StandIdle', 88, 160, 0, 0), ('Startle', 0, 24, 0, 0), ('ReedIdle', 20, 90, 0, 0), ('TakeOff', 0, 34, 0, .6), ('Fly', 0, 24, .6, .7), ('Fly', 0, 24, .7, .5), ('Land', 0, 48, .5, 0)],
    Beaver=[('GnawIdle', 0, 90, 0, 0), ('GnawIdle', 150, 240, 0, 0), ('Slap', 0, 50, 0, 0)] + [('RunLoop', 0, 16, 0, 0)] * 3 + [('Dive', 0, 40, 0, 0)] + [('Swim', 0, 24, 0, 0)] * 2,
    Tumbleweed=[('Rest', 100, 180, 0, 0), ('Peek', 0, 42, 0, 0)] + [('DashLoop', 0, 18, 0, 0)] * 3 + [('Bump', 0, 42, 0, 0)] + [('RollLoop', 0, 30, 0, 0)] * 2,
)
view, mid, wide = dict(Vulture=((-38, 10), 1.35, 4.9), Heron=((-38, 10), 1.55, 4.1), Beaver=((-48, 12), .72, 2.7), Tumbleweed=((-62, 9), .30, 2.9))[name]
for i in range(4):
    bpy.data.collections['LOD%d' % i].hide_render = bpy.data.collections['LOD%d' % i].hide_viewport = i != 0
studio.pose(rig, PLAY[name][0][0], 0)
studio.camera(s, view, target=(0, 0, mid), wide=wide)
s.render.use_persistent_data = True
s.cycles.denoising_prefilter = s.cycles.denoising_quality = 'FAST'
with tempfile.TemporaryDirectory() as d:
    k = 0
    for clip, a, b, z0, z1 in PLAY[name]:
        for f in range(a, b, step):
            rig.location.z = z0 + (z1 - z0) * (f - a) / (b - a)
            studio.pose(rig, clip, f)
            studio.render(s, '%s/%04d.png' % (d, k), size, size, samples)
            k += 1
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(30 // step), '-i', d + '/%04d.png', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', out], check=True)
print('FILM', name, k, 'frames')
