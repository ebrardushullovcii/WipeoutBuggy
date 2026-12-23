"""Small check pictures: python look.py <clip:frame:azimuth:height[:metres[:look]]> ...   -> work/look.png"""
from base import *
import studio, fir, clips

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30; R = {}; M = materials()
    for l in {(j.split(':') + ['flowers'])[5] if j.count(':') > 4 else 'flowers' for j in sys.argv[1:]}: b = Batch(3); fir.build(b, l); rig = armature('rig ' + l, fir.BONES); o = b.object(l, M, rig); clips.make(rig); R[l] = rig, o; print('OUT', l, tris(o), o.dimensions[:])
    px = int(os.getenv('PX', '520')); studio.light(V((0, 0, 0)), 14, int(os.getenv('SPP', '8')), -60); s.render.resolution_x = s.render.resolution_y = px; files = []
    for k, j in enumerate(sys.argv[1:]):
        q = j.split(':'); l = q[5] if len(q) > 5 else 'flowers'
        for n, (rig, o) in R.items(): o.hide_render = n != l
        play(R[l][0], 'Fir_' + q[0], int(q[1])); m = float(q[4]) if len(q) > 4 else 15; mid = V((0, 0, m * .43)); bpy.data.objects['lights'].location = mid; studio.aim(mid, float(q[2]), float(q[3]), m); s.render.filepath = HOME + '/work/look_%d.png' % k; bpy.ops.render.render(write_still=True); files.append(s.render.filepath)
    from PIL import Image
    w = min(5, len(files)); sheet = Image.new('RGB', (px * w, px * ((len(files) + w - 1) // w)))
    for k, f in enumerate(files): sheet.paste(Image.open(f).convert('RGB'), (k % w * px, k // w * px))
    sheet.save(HOME + '/work/look.png')
