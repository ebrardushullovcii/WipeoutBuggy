"""Small JPGs for the repo, each under 400 KB: python pictures.py [folder for full-size copies]    Reads the finished pictures in work/ and writes renders/"""
import io
import os
import shutil
import sys

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CARS = ('hero-buggy', 'monster-truck', 'ice-cream-truck', 'tow-truck', 'motorcycle', 'shopping-cart')
PICTURES = {'fling': 'fling', 'hold': 'hold', 'studio-fling': 'fling-close', 'on-hero-buggy-Board_Out': 'folded-on-hero-buggy'}
PICTURES |= {'studio-' + n: n for n in ('held', 'held-empty', 'folded', 'spring', 'top', 'duck', 'aim', 'lods', 'clips')}
PICTURES |= {'on-%s-Board_Hold' % c: 'on-' + c for c in CARS}

os.makedirs(HOME + '/renders', exist_ok=True)
for path, name in PICTURES.items():
    path = '%s/work/%s.png' % (HOME, path)
    im = Image.open(path).convert('RGB')
    for q in range(92, 40, -4):
        b = io.BytesIO()
        im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue())
    print(name, im.size, b.tell() // 1024, 'KB')
    if len(sys.argv) > 1: shutil.copyfile(path, os.path.join(sys.argv[1], name + '.png'))
