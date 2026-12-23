"""Wide pictures with several towers on the plain background of studio.py: python shots.py path-talk|path-book|bands|moves    -> work/<name>.png    env: PCT SPP"""
import os, sys
W = sys.argv.pop(); exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/studio.py').read().split("if __name__ == '__main__':")[0], 'studio.py', 'exec'))
from bpy_extras.object_utils import world_to_camera_view
from PIL import Image, ImageDraw, ImageFont
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; C = s.collection; LABELS = []
def words(t, p, red=False): LABELS.append((t, V(p), '#e8412c' if red else '#203648'))
def shoot(target, view, aspect, el=6, size=.021):
    "the picture, with the names under the towers"
    global PX; PX = int(2000 * int(os.getenv('PCT', '100')) / 100); s.render.film_transparent = False; picture(W, 0, el, target, view, aspect, light=view * .62); im = Image.open(SRC + '/work/studio-%s.png' % W).convert('RGB'); os.remove(SRC + '/work/studio-%s.png' % W); d = ImageDraw.Draw(im)
    for t, p, c in LABELS:
        q = world_to_camera_view(s, s.camera, p); f = ImageFont.truetype(ART + '/screens/fonts/BowlbyOne-Regular.ttf', int(size * PX * 2000 / 2000))
        d.multiline_text((q.x * im.width, (1 - q.y) * im.height), t, fill=c, font=f, anchor='ma', align='center', spacing=PX * .002)
    im.save(SRC + '/work/%s.png' % W)
if W.startswith('path'):
    T = W == 'path-talk'; gap = 18.5; N = ['Deep breath', 'The long cable', 'Power suit', 'Group hug', 'Bestseller', 'Maximum Volume'] if T else ['Side B', 'Fast forward', 'Box set', 'In-car audio', 'Podcast', 'Live on Air']
    for i in range(6): x = (i - 2.5) * gap; speaker(C, Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(-x * .0035, 4, 'Z'), i + 1 if T else 0, 0 if T else i + 1, 'idle', .5 * i, 'Nobody'); words('%d\n%s' % (i + 1, N[i]), (x, -4, -1.6), i in (2, 5))
    shoot((0, 0, 9.4 if T else 10.4), 113, 3.1 if T else 2.8, size=.0155)
if W == 'moves':
    L = [('talk', .5, 'Talks'), ('point', .46, 'Points: sweatband on'), ('tape_throw', .46, 'Throws a cassette'), ('knocked_out', 4, 'Battery empty')]; gap = 18.5
    for i, (m, t, n) in enumerate(L): x = (i - 1.5) * gap; speaker(C, Matrix.Translation((x, 0, 0)), 0, 0, m, t, 'Nobody'); words(n, (x, -4, -1.4))
    shoot((0, 0, 6.6), 75, 3, size=.0155)
if W == 'bands':                                           # one close-up per tower, nine in a grid
    N = {'BrainFreeze': 'Brain Freeze', 'BigPhony': 'Big Phony'}; L = ['Riptide', 'BrainFreeze', 'Gusto', 'Livewire', 'BigPhony', 'Gurgle', 'Kicker', 'Glare', 'Whistler']; PX = int(660 * int(os.getenv('PCT', '100')) / 100); grid = Image.new('RGB', (PX * 3, PX * 3)); f = ImageFont.truetype(ART + '/screens/fonts/BowlbyOne-Regular.ttf', PX // 15)
    for i, n in enumerate(L):
        bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; neighbour(s.collection, n, Matrix()); b = [o for o in s.objects if o.name.startswith('X_Band')]; q = [o.matrix_world @ V(p) for o in b for p in o.bound_box]; mid = sum(q, V()) / len(q); wide = max(max(p[k] for p in q) - min(p[k] for p in q) for k in (0, 1))
        picture(W, -20, 12, mid - Z * wide * .28, wide * 1.75, 1, light=max(12, wide * 2)); p = SRC + '/work/studio-%s.png' % W; im = Image.open(p).convert('RGB'); os.remove(p); ImageDraw.Draw(im).text((PX / 2, PX * .985), N.get(n, n), fill='#203648', font=f, anchor='md', stroke_width=PX // 160, stroke_fill='white'); grid.paste(im, (i % 3 * PX, i // 3 * PX))
    grid.save(SRC + '/work/%s.png' % W)
