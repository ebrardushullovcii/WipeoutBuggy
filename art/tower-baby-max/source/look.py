"""Quick check pictures: python look.py name view ...    view: Baby:clip:frame:azimuth:height[:x,y,z:size]    -> work/<name>.png
LEVEL=4 shows the parts of that level, SEAT=0 leaves the seat out, PX and SPP set size and samples of each picture."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for script in ('start.py', 'max.py'): exec(compile(open(HERE + '/' + script, encoding='utf8').read(), script, 'exec'))
from PIL import Image

s = begin(); build(); seat = bring_seat() if os.getenv('SEAT') != '0' else {}; studio(); level = int(os.getenv('LEVEL', '1')); px = int(os.getenv('PX', '520')); files = []; extra = {'Seat_Mobile': 2, 'Mobile_Toys': 2, 'Seat_Milk': 3, 'Seat_Crown': 4}
print('triangles', tris(bpy.data.objects['Baby_Max']))
for i, view in enumerate(sys.argv[2:]):
    who, clipname, f, az, el, *more = view.split(':'); target = [float(v) for v in more[0].split(',')] if more else (0, 0, .47); size = float(more[1]) if more else 1.02
    for n, o in seat.items():
        if o.type == 'MESH': o.hide_render = level < extra.get(n, 0)
    play(clipname); s.frame_set(int(f)); snapshot('%s-%d' % (sys.argv[1], i), float(az), float(el), target, size, (px, px), int(os.getenv('SPP', '12'))); files.append(WORK + '/%s-%d.png' % (sys.argv[1], i))
n = min(4, len(files)); sheet = Image.new('RGB', (px * n, px * ((len(files) - 1) // n + 1)))
for i, f in enumerate(files): sheet.paste(Image.open(f).convert('RGB'), (i % n * px, i // n * px)); os.remove(f)
sheet.save(WORK + '/%s.png' % sys.argv[1])
