"""Quick check pictures: python look.py name view ...    view: baby:clip:frame:azimuth:height[:x,y,z:size]    -> work/<name>.png
LEVEL=4 shows the parts of that level, SEAT=0 leaves the seat out, PX and SPP set size and samples of each picture."""
import os
import sys

exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec')); exec(compile(open(SOURCE + '/babies.py', encoding='utf8').read(), 'babies.py', 'exec'))
from PIL import Image

s = begin(); build(); seat = bring_seat() if os.getenv('SEAT') != '0' else {}; studio(); level = int(os.getenv('LEVEL', '1')); px = int(os.getenv('PX', '520')); files = []
print('triangles', {o.name: tris(o) for o in bpy.data.objects if o.type == 'MESH' and o.name not in seat})
for n, l in (('Seat_Mobile', 2), ('Mobile_Toys', 2), ('Seat_Milk', 3), ('Seat_Crown', 4)):
    if n in seat: seat[n].hide_render = level < l
for i, view in enumerate(sys.argv[2:]):
    who, clipname, f, az, el, *more = view.split(':'); target = [float(v) for v in more[0].split(',')] if more else (0, 0, .47); size = float(more[1]) if more else 1.02
    if who.startswith('Shot'): target, size = (more and target or (0, .05, 0)), (float(more[1]) if more else .8)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name not in seat: o.hide_render = o.name != ('Baby_' + who if who in BABIES else who)
    for o in seat.values():
        if o.type == 'MESH' and o.name not in ('Seat_Mobile', 'Mobile_Toys', 'Seat_Milk', 'Seat_Crown'): o.hide_render = who.startswith('Shot')
    play(clipname); s.frame_set(int(f)); snapshot('look%d' % i, float(az), float(el), target, size, (px, px), int(os.getenv('SPP', '12'))); files.append(WORK + '/look%d.png' % i)
n = min(4, len(files)); sheet = Image.new('RGB', (px * n, px * ((len(files) - 1) // n + 1)))
for i, f in enumerate(files): sheet.paste(Image.open(f).convert('RGB'), (i % n * px, i // n * px)); os.remove(f)
sheet.save(WORK + '/%s.png' % sys.argv[1])
