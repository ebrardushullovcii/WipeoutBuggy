"""Turns the finished pictures in work/ into small JPGs for renders/, under 400 KB each: python pictures.py"""
import glob
import os
from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(HOME + '/renders', exist_ok=True)
for path in sorted(glob.glob(HOME + '/work/studio-*.png')) + [HOME + '/work/ghosts.png']:
    name = os.path.basename(path)[:-4].removeprefix('studio-'); out = HOME + '/renders/%s.jpg' % name; quality = 88; im = Image.open(path).convert('RGB')
    if im.width > 1600: im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    while True:
        im.save(out, quality=quality, optimize=True, progressive=True)
        if os.path.getsize(out) < 390_000: break
        quality -= 4
    print(name, im.size, os.path.getsize(out) // 1000, 'KB')
