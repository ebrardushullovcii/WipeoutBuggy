"""Small JPGs for the repo, each under 400 KB: python pictures.py [folder]    Reads the finished PNGs in work/ and writes renders/. With a folder, the full pictures are copied there too"""
import io
import os
import shutil
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(HERE + '/../renders', exist_ok=True)
for name in ('flow', 'pool', 'studio-front', 'studio-back', 'studio-gurgle', 'studio-peek', 'studio-max', 'studio-hush', 'studio-fountain', 'studio-tub', 'studio-bliss', 'studio-ring', 'studio-distance'):
    file = '%s/work/%s.png' % (HERE, name)
    if not os.path.exists(file): print('missing', name); continue
    if len(sys.argv) > 1: os.makedirs(sys.argv[1], exist_ok=True); shutil.copyfile(file, '%s/%s.png' % (sys.argv[1], name.replace('studio-', '')))
    im = Image.open(file).convert('RGB'); k = 1600 if name in ('flow', 'pool', 'studio-front', 'studio-back', 'studio-distance') else 1000; im.thumbnail((k, k), Image.LANCZOS)
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/../renders/%s.jpg' % (HERE, name.replace('studio-', '')), 'wb').write(b.getvalue()); print('OUT', name, im.size, b.tell() // 1024, 'KB')
