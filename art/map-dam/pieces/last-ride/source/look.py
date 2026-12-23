"""Small check pictures straight from the scripts: python look.py <file> <piece> <clip> <frame:azimuth:height[:zoom:x:y:z]> ...   -> work/look.png. PX, SPP and LOD are optional."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import studio
module, piece, action, jobs = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30
M = __import__(module); spec = M.SPEC if hasattr(M, 'SPEC') else M.SPECS[piece]
b = Batch(3); spec['build'](b); rig = armature(piece, spec['bones']); lod = int(os.getenv('LOD', 0)); T = sum(len(f) - 2 for f in b.f); o = b.object(piece, materials(), rig, max(0, lod - 1), 1, None if not lod else int(T * spec['lods'][lod - 1])); spec['clips'](rig); [print('  ', q, n) for q, n in sorted(b.count.items(), key=lambda q: -q[1])[:14]]; print('OUT', piece, T, 'triangles, shown', tris(o))
mid, size = spec['view']; files = []; px = int(os.getenv('PX', '620')); studio.light(V(mid), size, int(os.getenv('SPP', '10'))); s.render.resolution_x = s.render.resolution_y = px
for k, j in enumerate(jobs):
    q = [float(x) for x in j.split(':')]; play(rig, action, int(q[0])); studio.aim(V(q[4:7]) if len(q) > 6 else V(mid), q[1], q[2], size / (q[3] if len(q) > 3 else 1)); s.render.filepath = HOME + '/work/look_%d.png' % k; bpy.ops.render.render(write_still=True); files.append(s.render.filepath)
from PIL import Image
w = min(3, len(files)); sheet = Image.new('RGB', (px * w, px * ((len(files) + w - 1) // w)))
for k, f in enumerate(files): sheet.paste(Image.open(f).convert('RGB'), (k % w * px, k // w * px))
sheet.save(HOME + '/work/look.png')
