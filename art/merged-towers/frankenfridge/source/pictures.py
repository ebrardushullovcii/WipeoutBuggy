"""Small JPGs for the repo, each under 400 KB: python pictures.py [folder]    Reads the finished PNGs and writes renders/"""
import io
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); FROM = sys.argv[1] if len(sys.argv) > 1 else HERE + '/work'; os.makedirs(HERE + '/../renders', exist_ok=True)
a, b = (Image.open('%s/%s.png' % (FROM, n)).convert('RGB') for n in ('before', 'after')); w = Image.new('RGB', (a.width, a.height * 2 + 12), 'white'); w.paste(a, (0, 0)); w.paste(b, (0, a.height + 12)); w.save(FROM + '/before-after.png')
for name in ('march', 'street', 'studio-front', 'studio-back', 'studio-face', 'studio-face-awake', 'studio-fridge', 'studio-door', 'studio-snowmen', 'studio-hug', 'studio-life-of-a-snowman', 'studio-lightning', 'studio-knocked-out', 'studio-distance', 'before-after'):
    im = Image.open('%s/%s.png' % (FROM, name)).convert('RGB'); im.thumbnail((1600, 1600), Image.LANCZOS)
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/../renders/%s.jpg' % (HERE, name.replace('studio-', '')), 'wb').write(b.getvalue()); print('OUT', name, im.size, b.tell() // 1024, 'KB')
