"""The picture of a boss for the screens, cut out with the dark and light rim that all of them have: python3 icon.py rita Entrance:84 0,-26,9.5 0,0,8.2 34 rigged-rita"""
import importlib, sys
from kit import *
from PIL import Image, ImageFilter
import numpy as np
who, pose, eye, to, view, name = sys.argv[1:7]; L = importlib.import_module(who); b = L.build(); keep = list(b.parts) + [b.A]
for o in keep: bpy.context.scene.collection.objects.unlink(o)
studio(False, keep)
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o not in keep: bpy.data.objects.remove(o)  # no floor
for o in keep: bpy.context.scene.collection.objects.link(o)
clip, f, *st = pose.split(':'); b.use(clip, int(f), int(st[0]) if st else 0); s = bpy.context.scene; s.render.film_transparent = True; s.cycles.samples = 24; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
shoot('/tmp/icon.png', [float(x) for x in eye.split(',')], [float(x) for x in to.split(',')], float(view), (960, 960))
im = Image.open('/tmp/icon.png').convert('RGBA'); box = im.getchannel('A').point(lambda a: 255 * (a > 40)).getbbox(); im = im.crop(box); k = 900 / max(im.size); im = im.resize([round(x * k) for x in im.size], Image.LANCZOS)
big = Image.new('RGBA', (1024, 1024)); big.alpha_composite(im, ((1024 - im.width) // 2, (1024 - im.height) // 2)); a = big.getchannel('A')
def grown(r): return Image.fromarray((np.clip(np.asarray(a.filter(ImageFilter.GaussianBlur(r)), float) - 8, 0, 20) * 12.75).astype('uint8'))
out = Image.new('RGBA', big.size); out.paste(Image.new('RGBA', big.size, '#fff6e2'), mask=grown(17)); out.paste(Image.new('RGBA', big.size, '#0b2238'), mask=grown(13)); out.alpha_composite(big); art = HERE.parents[2]
out.resize((512, 512), Image.LANCZOS).save(art / 'screens' / 'unreal' / 'icons' / f'enemy-boss-{name}.png'); out.resize((256, 256), Image.LANCZOS).save(art / 'screens' / 'img' / 'icons' / f'enemy-boss-{name}.png')
