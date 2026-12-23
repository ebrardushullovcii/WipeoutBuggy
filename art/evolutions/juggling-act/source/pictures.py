"""Small JPGs for renders/ from the large pictures in work/, and level 5 next to the evolution: python pictures.py <folder> [folder for full-size copies]"""
import glob
import os
import sys

from PIL import Image

EVO = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); NAME = sys.argv[1]; FULL = sys.argv[2] if len(sys.argv) > 2 else None
WORK, OUT = os.path.join(EVO, NAME, 'work'), os.path.join(EVO, NAME, 'renders'); os.makedirs(OUT, exist_ok=True); scene = NAME.replace('-', '_')


def save(im, name, width):
    if FULL:
        os.makedirs(FULL, exist_ok=True); im.save(os.path.join(FULL, name + '.jpg'), quality=95, subsampling=0)
    im = im.copy(); im.thumbnail((width, width), Image.LANCZOS)
    for q in range(90, 40, -4):
        im.save(os.path.join(OUT, name + '.jpg'), quality=q, optimize=True, progressive=True)
        if os.path.getsize(os.path.join(OUT, name + '.jpg')) < 390_000: break
    print('OUT', name, im.size, os.path.getsize(os.path.join(OUT, name + '.jpg')) // 1000, 'KB')


load = lambda n: Image.open(os.path.join(WORK, n + '.png')).convert('RGB')
save(load(scene), NAME, 1600)
for work, name in ((scene + '-circle', 'circle-in-the-game'), ('laps', 'laps'), ('parcel', 'parcel-in-the-game')):
    if os.path.exists(os.path.join(WORK, work + '.png')): save(load(work), name, 1200)
a, b = load(scene + '-level-5'), load(scene); both = Image.new('RGB', (a.width * 2 + 16, a.height), 'white'); both.paste(a, (0, 0)); both.paste(b, (a.width + 16, 0)); save(both, 'compare-with-level-5', 1800)
for f in sorted(glob.glob(os.path.join(WORK, 'studio-*.png'))):
    if '_lod' not in f: save(Image.open(f).convert('RGB'), os.path.basename(f)[7:-4], 1200)
