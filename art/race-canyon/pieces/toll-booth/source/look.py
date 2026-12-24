"""Small check pictures: python look.py <clip:frame:azimuth:height[:metres[:x:y:z]]> ...   -> work/look.png"""
from base import *
import studio, guard, wake, barrier

if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30; R = {}; M = materials()
    for l, m, c in (('booth', guard, wake.make), ('paper', barrier, barrier.clips)): b = Batch(3); m.build(b); rig = armature('rig ' + l, m.BONES); o = b.object(l, M, rig); c(rig); R[l] = rig, o; print('OUT', l, tris(o), o.dimensions[:])
    px = int(os.getenv('PX', '520')); studio.light(V((0, 0, 0)), 12, int(os.getenv('SPP', '8')), -60); s.render.resolution_x = s.render.resolution_y = px; files = []
    for k, j in enumerate(sys.argv[1:]):
        q = j.split(':'); l = 'paper' if 'Paper' in q[0] else 'booth'
        for n, (rig, o) in R.items(): o.hide_render = n != l
        play(R[l][0], 'Toll_' + q[0], int(q[1])); m = float(q[4]) if len(q) > 4 else 11; mid = V([float(x) for x in q[5:8]]) if len(q) > 7 else V((0, 0, m * .38)); bpy.data.objects['lights'].location = mid; studio.aim(mid, float(q[2]), float(q[3]), m); s.render.filepath = HOME + '/work/look_%d.png' % k; bpy.ops.render.render(write_still=True); files.append(s.render.filepath)
    from PIL import Image
    w = min(4, len(files)); sheet = Image.new('RGB', (px * w, px * ((len(files) + w - 1) // w)))
    for k, f in enumerate(files): sheet.paste(Image.open(f).convert('RGB'), (k % w * px, k // w * px))
    sheet.save(HOME + '/work/look.png')
