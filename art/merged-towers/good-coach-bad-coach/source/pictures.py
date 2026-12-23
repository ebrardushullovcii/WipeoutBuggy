"""Small JPGs for the repo, each under 400 KB: python pictures.py [folder]    Reads the finished PNGs in work/ and writes renders/. With a folder, the full pictures are copied there too"""
import io
import os
import shutil
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); os.makedirs(HERE + '/../renders', exist_ok=True)
SHORT = lambda n: 'cards' if n == 'studio-score' else n.replace('studio-', '')
for name in ('orders', 'crash', 'score', *('studio-' + n for n in ('front', 'back', 'heads', 'kid', 'shout', 'bonk', 'score', 'towel', 'plan', 'coolers', 'road', 'surfers', 'distance'))):
    file = '%s/work/%s.png' % (HERE, name)
    if not os.path.exists(file): print('missing', name); continue
    if len(sys.argv) > 1: os.makedirs(sys.argv[1], exist_ok=True); shutil.copyfile(file, '%s/%s.png' % (sys.argv[1], SHORT(name)))
    im = Image.open(file).convert('RGB'); k = 1600 if name in ('orders', 'crash', 'score', 'studio-front', 'studio-back', 'studio-road', 'studio-surfers', 'studio-distance') else 1000; im.thumbnail((k, k), Image.LANCZOS)
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/../renders/%s.jpg' % (HERE, SHORT(name)), 'wb').write(b.getvalue()); print('OUT', name, im.size, b.tell() // 1024, 'KB')
