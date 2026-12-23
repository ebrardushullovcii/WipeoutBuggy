"""Small JPGs for the repo, each under 400 KB: python pictures.py [folder]    Reads the finished PNGs and writes renders/"""
import io
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); FROM = sys.argv[1] if len(sys.argv) > 1 else HERE + '/work'; os.makedirs(HERE + '/../renders', exist_ok=True)
for name in ('ride', 'riders', 'studio-front', 'studio-gurgle-sucks', 'studio-megaphone', 'studio-distance'):
    im = Image.open('%s/%s.png' % (FROM, name)).convert('RGB'); im.thumbnail((1600, 1600), Image.LANCZOS)
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/../renders/%s.jpg' % (HERE, name.replace('studio-', '')), 'wb').write(b.getvalue()); print('OUT', name, im.size, b.tell() // 1024, 'KB')
