"""Small check pictures straight from the scripts: python look.py <frame:azimuth:height[:metres:x:y:z]> ...   -> work/look.png. x y z are seen from the tub. PX, SPP, LOD and CLIP are optional."""
from base import *
import studio, tub, rider

def scene(lod=0):
    s = bpy.context.scene; s.render.fps = 30; b = Batch(3); tub.build(b); rig = armature('Pipe Tub rig', tub.BONES); full = sum(len(f) - 2 for f in b.f); o = b.object('Pipe Tub', materials(), rig, max(0, lod - 1), 1, None if not lod else int(full * tub.SPEC['lods'][lod - 1])); tub.clips(rig)
    arm, meshes, own = rider.bring(); rider.make(rider.Poses(arm, own)); rider.sit(arm, rig); return rig, arm, o, full

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; rig, arm, o, full = scene(int(os.getenv('LOD', 0))); print('OUT', full, 'triangles, shown', tris(o)); px = int(os.getenv('PX', '560')); C = os.getenv('CLIP', 'Launch'); studio.light(V((0, 0, 0)), 12, int(os.getenv('SPP', '8')), -60); s.render.resolution_x = s.render.resolution_y = px; files = []
    for k, j in enumerate(sys.argv[1:]):
        q = [float(x) for x in j.split(':')]; play(rig, 'Tub_' + C, int(q[0])); play(arm, 'Tub_Rider_' + C, int(q[0])); play(rig, 'Tub_' + C, int(q[0])); M = rig.matrix_world @ rig.pose.bones['tub'].matrix @ rig.data.bones['tub'].matrix_local.inverted(); mid = M @ V(q[4:7] if len(q) > 6 else (0, 0, 2.6))
        bpy.data.objects['lights'].location = mid; studio.aim(mid, q[1], q[2], q[3] if len(q) > 3 else 12); s.render.filepath = HOME + '/work/look_%d.png' % k; bpy.ops.render.render(write_still=True); files.append(s.render.filepath)
    from PIL import Image
    w = min(4, len(files)); sheet = Image.new('RGB', (px * w, px * ((len(files) + w - 1) // w)))
    for k, f in enumerate(files): sheet.paste(Image.open(f).convert('RGB'), (k % w * px, k // w * px))
    sheet.save(HOME + '/work/look.png')
