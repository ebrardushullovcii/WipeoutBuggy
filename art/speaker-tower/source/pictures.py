"""JPGs under 400 KB from work/ into renders/: python pictures.py [folder for the full pictures]"""
import glob, io, os, shutil, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE) + '/renders/'; WIDE = ['action', 'seat', 'keynote', 'on-air', 'path-talk', 'path-book', 'moves', 'bands']; CLOSE = ['front', 'back', 'face', 'belly', 'hands', 'jacket', 'cassette', 'sweatband', 'levels']
for n in WIDE + CLOSE:
    p = HERE + '/work/%s%s.png' % ('studio-' if n in CLOSE else '', n)
    if not os.path.exists(p): print('missing', n); continue
    im = Image.open(p).convert('RGB'); im = im.resize((1000, round(1000 * im.height / im.width)), Image.LANCZOS) if n in CLOSE else im
    for q in (92, 88, 84, 80, 74, 68):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True)
        if b.tell() < 390000: break
    open(OUT + n + '.jpg', 'wb').write(b.getvalue()); print(n, im.size, q, b.tell() // 1000, 'KB')
    if len(sys.argv) > 1: shutil.copyfile(p, sys.argv[1] + '/max-%s.png' % n)
