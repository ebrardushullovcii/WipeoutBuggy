"""Quick pictures: python view.py file out.png columns size [clip:frame:step:view[:lod]] ..."""
import sys; A = sys.argv[1:]; sys.argv = sys.argv[:1]
from base import *
import lord, moves
from PIL import Image
bpy.ops.wm.open_mainfile(filepath=A[0]); n = int(A[3]); T = []; arm = D.objects.get('LT_Rig')
exec(__import__('inspect').getsource(kit.quick).replace("'OPTIX'", "'OPENIMAGEDENOISE'"), kit.__dict__)
for a in A[4:]:
    c, f, step, v, *l = a.split(':'); l = l[0] if l else '0'
    if arm and c: moves.anim.use(arm, c, int(f))
    for o in D.objects:
        if o.name.startswith('LT_S'): h = step not in o.name.split('_')[1] or (o.name[-4:-1] == 'LOD' and o.name[-1] != l) or (not c and 'Roll' in o.name); o.hide_render = h; o.hide_viewport = False; o.hide_set(False)
    p, t, z = lord.VIEWS[v]; p_ = WORK + '/v%d.png' % os.getpid(); kit.quick(p_, p, t, z, (n, int(n * .9)), int(os.getenv('SPP', 6)), -.1); T.append(Image.open(p_).convert('RGB'))
k = int(A[2]); w, h = T[0].size; s = Image.new('RGB', (w * k, h * -(-len(T) // k))); [s.paste(m, (i % k * w, i // k * h)) for i, m in enumerate(T)]; s.save(A[1])
