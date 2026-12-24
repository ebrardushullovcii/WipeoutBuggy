"""The small pictures for this folder and the full ones for the person: ../work/<name>.png to ../renders/<name>.jpg, all under 400 KB.   jpg.py [folder for the full pictures]"""
import os, sys
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(R + '/renders', exist_ok=True); ONE = 'hero coast freshcut chase side rear weapons weapons-back lods'.split(); FULL = sys.argv[1] if len(sys.argv) > 1 else None
sheet = lambda names, cols=2: (lambda a: [s := Image.new('RGB', (a[0].width * cols, a[0].height * -(-len(a) // cols)))] and ([s.paste(p, (i % cols * a[0].width, i // cols * a[0].height)) for i, p in enumerate(a)], s)[1])([Image.open('%s/work/%s.png' % (R, n)).convert('RGB') for n in names])


def save(im, name):
    if FULL: im.save('%s/%s.jpg' % (FULL, name), quality=90)
    im.thumbnail((1600, 2000)); q = 88
    while True:
        im.save('%s/renders/%s.jpg' % (R, name), quality=q, optimize=True, progressive=True)
        if os.path.getsize('%s/renders/%s.jpg' % (R, name)) < 395e3: break
        q -= 5


for n in ONE: save(sheet([n], 1), n)
save(sheet(['face', 'gnome', 'bag', 'full', 'deck', 'chute']), 'close-ups'); save(sheet(['under'], 1), 'under')
for n, f in (('haybale', 'haybale'), ('board', 'board/work/lawnmower'), ('ghost', 'studio-front'), ('ghost-stripe', 'studio-stripe'), ('ghost-moves', 'studio-moves')): save(sheet([f], 1), n)
print('RESULT', {f: os.path.getsize(R + '/renders/' + f) // 1000 for f in sorted(os.listdir(R + '/renders'))})
