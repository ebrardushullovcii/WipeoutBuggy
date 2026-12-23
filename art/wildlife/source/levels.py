"""All four levels of detail side by side, large, and below as small as they are when the game uses them. python levels.py <folder> <samples> <animal>"""
import sys, importlib
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bpy
import studio
from PIL import Image
from build import ALL
out, samples = Path(sys.argv[1]), int((sys.argv + [8, 8])[2])
CLIP = dict(Vulture=('SitIdle', 0), Heron=('StandIdle', 0), Beaver=('GnawIdle', 0), Tumbleweed=('RollLoop', 9))
FAR = dict(Vulture=1.75, Heron=2.6, Beaver=1.55, Tumbleweed=2.1)
name = sys.argv[3]
mod = importlib.import_module(name.lower())
bpy.ops.wm.open_mainfile(filepath=str(HERE.parent / (name + '.blend')))
s, rig = bpy.context.scene, bpy.data.objects[name]
studio.light(s, ground=mod.FLOOR)
studio.pose(rig, *CLIP[name])
im = Image.new('RGB', (4 * 400, 560), (201, 214, 220))
for lod in range(4):
    for i in range(4):
        c = bpy.data.collections['LOD%d' % i]
        c.hide_render = c.hide_viewport = i != lod
    studio.camera(s, (-52, 8) if name == 'Tumbleweed' else 'q', 60, target=(0, 0, mod.FLOOR + FAR[name] * .5), wide=FAR[name] * 1.25)
    p = str(out / ('%s-one-level.png' % name.lower()))
    studio.render(s, p, 400, 400, samples)
    im.paste(Image.open(p).convert('RGB'), (400 * lod, 0))
    # 1080 lines, the game's 22 mm lens: a metre at 10 m is about 66 lines
    far = (8, 22, 50, 100)[lod]
    px = max(4, round(FAR[name] * 1.25 * 666 / far))
    studio.render(s, p, min(px, 400), min(px, 400), 64)
    t = Image.open(p).convert('RGB')
    if t.height > 150:
        t = t.resize((150, 150))
    im.paste(t, (400 * lod + 200 - t.width // 2, 480 - t.height // 2))
im.save(out / ('levels-%s.png' % name.lower()))
Path(p).unlink()
