"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and work/final/, and writes renders/"""
import glob
import io
import os
from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(HOME + '/renders', exist_ok=True)
FINAL = [(p, os.path.basename(p)[7:-4]) for p in sorted(glob.glob(HOME + '/work/studio-*.png'))] + [(p, 'on-the-coast') for p in glob.glob(HOME + '/work/final/*.png')]
for path, name in FINAL:
    im = Image.open(path).convert('RGB')
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue()); print('OUT', name, im.size, b.tell() // 1024, 'KB')
