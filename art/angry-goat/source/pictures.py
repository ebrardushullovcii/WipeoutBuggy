"""Small JPGs for the repo, each under 400 KB: python pictures.py [folder for full-size copies]    Reads the finished pictures in work/ and writes renders/"""
import io
import os
import shutil
import sys
from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {n: n for n in ('butt', 'butt-close', 'butt-from-above', 'chase')} | {'studio-goat' + n: 'goat' + n for n in ('', '-back', '-face', '-side', '-towel', '-butt', '-hold', '-fly', '-shake', '-leave')} | {'levels': 'levels'}

os.makedirs(HOME + '/renders', exist_ok=True)
side = ['%s/work/studio-goat%s.png' % (HOME, n) for n in ('', '_lod1', '_lod2')]
if all(map(os.path.exists, side)):    # the full goat and the two lighter ones next to each other
    levels = Image.new('RGB', (2400, 800))
    for i, p in enumerate(side): levels.paste(Image.open(p).convert('RGB').resize((800, 800), Image.LANCZOS), (800 * i, 0))
    levels.save(HOME + '/work/levels.png')
for path, name in PICTURES.items():
    path = '%s/work/%s.png' % (HOME, path)
    if not os.path.exists(path): print('missing', name); continue
    im = Image.open(path).convert('RGB')
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue()); print(name, im.size, b.tell() // 1024, 'KB')
    if len(sys.argv) > 1: os.makedirs(sys.argv[1], exist_ok=True); shutil.copyfile(path, os.path.join(sys.argv[1], name + '.png'))
