"""A strip of moments from a clip: python strip.py <clip> <view> <frame> ... -> work/strip.png    view like in look.py, OUT names the file"""
import os
import sys

clip, view, frames = sys.argv[1], sys.argv[2], [float(f) for f in sys.argv[3:]]
sys.argv = ['look.py', view]
os.environ['CLIP'], os.environ['FRAME'], os.environ['ONLY_SET_UP'] = clip, str(frames[0]), '1'
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/look.py', encoding='utf8').read())
im = []
name = os.getenv('OUT', 'strip')
for f in frames:
    set_pose(rig, clip, f)
    s.render.filepath = '%s/work/%s_.png' % (HOME, name)
    bpy.ops.render.render(write_still=True)
    im.append(Image.open(s.render.filepath).convert('RGB'))
os.remove(s.render.filepath)
n = min(4, len(im)); W_, H_ = im[0].size
sheet = Image.new('RGB', (W_ * n, H_ * ((len(im) + n - 1) // n)))
for k, i in enumerate(im): sheet.paste(i, (k % n * W_, k // n * H_))
sheet.save('%s/work/%s.png' % (HOME, name))
