"""A strip of moments from a clip: python strip.py <clip> <view> <frame> ... -> work/strip-<clip>.png    view like in look.py"""
import os
import sys

clip, view, frames = sys.argv[1], sys.argv[2], [float(f) for f in sys.argv[3:]]
sys.argv = ['look.py', view]
os.environ['CLIP'], os.environ['FRAME'] = clip, str(frames[0])
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/look.py', encoding='utf8').read())
im = []
for f in frames:
    set_pose(rig, clip, f)
    s.render.filepath = HOME + '/work/strip_%s.png' % clip
    bpy.ops.render.render(write_still=True)
    im.append(Image.open(s.render.filepath).convert('RGB'))
n = min(4, len(im)); W_, H_ = im[0].size
sheet = Image.new('RGB', (W_ * n, H_ * ((len(im) + n - 1) // n)))
for k, i in enumerate(im): sheet.paste(i, (k % n * W_, k // n * H_))
sheet.save(HOME + '/work/strip-%s.png' % clip)
