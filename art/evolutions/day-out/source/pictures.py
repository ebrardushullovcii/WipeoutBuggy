"""Small JPGs for renders/ of both evolutions, from the large PNGs in work/: python pictures.py"""
import glob
import os

from PIL import Image

EVOLUTIONS = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
for name in ('day-out', 'spare-sheets'):
    out = os.path.join(EVOLUTIONS, name, 'renders')
    os.makedirs(out, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(EVOLUTIONS, name, 'work', 'studio-*.png'))) + [os.path.join(EVOLUTIONS, name, 'work', 'in-the-game.png')]:
        im = Image.open(f).convert('RGB')
        im.thumbnail((1600, 1100), Image.LANCZOS)
        target = os.path.join(out, os.path.basename(f)[:-4].replace('studio-', '') + '.jpg')
        for q in (90, 86, 82, 76, 70):
            im.save(target, quality=q, optimize=True, progressive=True)
            if os.path.getsize(target) < 400_000: break
        print(name, os.path.basename(target), im.size, os.path.getsize(target) // 1000, 'KB')
