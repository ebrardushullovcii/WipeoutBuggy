"""Tests the strips on the game's own pictures.   python film.py sheet | film | stills | close | far

  sheet   ../renders/all-strips.mp4         every strip next to the others, moving
  film    ../renders/in-the-game.mp4        over the driving film from Unreal and pictures of a merged tower
  stills  ../renders/in-the-game-*.jpg      one moment of each scene
  close   ../renders/close-*.jpg            four moments of each strip
  far     ../renders/from-the-driver.jpg    the same strips at 8 to 64 m
Needs ffmpeg."""
import os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from preview import HERE, ROW, put

ART = os.path.join(HERE, '..', '..', '..'); OUT = os.path.join(HERE, '..', 'renders'); FPS = 30
FONT = lambda n: ImageFont.truetype(os.path.join(ART, 'screens', 'fonts', 'BowlbyOne-Regular.ttf'), n)
PAINT = dict(Bolt_Link='teal', Bolt_Strike='storm', Shock_Ball='blue', Shock_Ring='storm', Spark_Burst='spark', Spark_Spray='spark', Twinkle='gold', Embers='fire', Fog_Creep='cold', Cold_Breath='cold', Smoke_Puff='smoke', Smoke_Column='soot', Boom='boom', Flame='fire', Flame_Jet='fire', Fire_Glow='fire')
GRASS, SAND, SKY, NIGHT, CLAY = (112, 150, 66), (206, 156, 104), (146, 180, 214), (52, 50, 78), (176, 96, 62)
GROUND = dict(Bolt_Link=GRASS, Bolt_Strike=SKY, Shock_Ball=SAND, Shock_Ring=GRASS, Spark_Burst=NIGHT, Spark_Spray=CLAY, Twinkle=SKY, Embers=NIGHT, Fog_Creep=GRASS, Cold_Breath=CLAY, Smoke_Puff=SAND, Smoke_Column=SKY, Boom=SKY, Flame=SAND, Flame_Jet=NIGHT, Fire_Glow=NIGHT)


def write(name, frames, w, h, crf=20):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', os.path.join(OUT, name)], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()


def footage(start, seconds, w=1280, h=720):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', os.path.join(ART, 'playtests/01-driving/driving.mp4'), '-t', str(seconds), '-vf', f'fps={FPS},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


def still(path, box, w=1280, h=720): return np.asarray(Image.open(os.path.join(ART, path)).convert('RGB').crop(box).resize((w, h), Image.LANCZOS))


def middle(im, name, look, t, box, paint, fill=.94, **k):
    """The whole cell in the middle of a box."""
    r = ROW[name]; x, y, w, h = box; cw, ch = float(r['CellWidthM']), float(r['CellHeightM']); px = min(w / cw, h / ch) * fill
    put(im, name, look, t, x + w / 2 + (float(r['PivotU']) - .5) * cw * px, y + h / 2 + (float(r['PivotV']) - .5) * ch * px, px, paint, **k)


# ---------------------------------------------------------------- every strip, moving

def sheet_frame(i):
    t = i / FPS; w, h = 480, 270; im = np.zeros((h * 4, w * 4, 3), np.uint8)
    for k, name in enumerate(PAINT):
        r = ROW[name]; x, y = k % 4 * w, k // 4 * h; tile = np.empty((h, w, 3), np.uint8); tile[:] = GROUND[name]; n = int(r['FramesPerLook']); looks = int(r['Looks']); fps = float(r['Fps'])
        for j in range(looks):
            s = t if r['Loop'] == 'True' else (t + j * .35) % (n / fps + .3); middle(tile, name, j, s, (w / looks * j, 0, w / looks, h - 34), PAINT[name])
        im[y:y + h, x:x + w] = tile
    p = Image.fromarray(im); d = ImageDraw.Draw(p); f = FONT(17)
    for k, name in enumerate(PAINT): d.text((k % 4 * w + w / 2, k // 4 * h + h - 19), name.replace('_', ' ').upper(), font=f, fill='#FFF3DC', stroke_width=3, stroke_fill='#1D2438', anchor='mm')
    for k in range(1, 4): d.line((k * w, 0, k * w, h * 4), fill='#1D2438', width=4); d.line((0, k * h, w * 4, k * h), fill='#1D2438', width=4)
    return np.asarray(p)


# ---------------------------------------------------------------- in the game

class Road:
    """The camera behind the car. Height, focal length and horizon were measured in the film."""

    def __init__(s, w=1280, horizon=.3, high=3.27, focal=.5, mid=.5): s.f, s.mx, s.my, s.high = focal * w, mid * w, horizon * w * 9 / 16, high
    def put(s, im, name, look, t, x, z, paint, size=1., up=0., solid=1., **k):
        if z < 2.6: return
        px = s.f / z; put(im, name, look, t, s.mx + x * px, s.my + (s.high - up) * px, px * size, paint, squash=s.high / z if ROW[name]['Facing'] == 'Ground' else 1., solid=solid * np.clip((z - 2.5) / 3.5, 0, 1), **k)

    def link(s, im, a, b, t, paint, size=1.):
        """Bolt_Link between two places on the screen (x, y, pixels per metre), in as many pieces as it needs."""
        (x0, y0, k0), (x1, y1, k1) = a, b; long = np.hypot(x1 - x0, y1 - y0); turn = np.arctan2(y1 - y0, x1 - x0); n = max(1, round(long / (8 * size * (k0 + k1) / 2)))
        for i in range(n): put(im, 'Bolt_Link', 0, t + i * .37, x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n, long / n / 8, paint, turn=turn)


def storm(im, t):
    """Livewire's cloud strikes the road, and a lightning link holds on to a tower on the left."""
    R = Road(); jobs = []
    for t0, x, z, look in ((.1, 4.4, 34, 0), (.6, -4.8, 38, 1), (1.05, 5.2, 36, 0), (1.5, -4.2, 38, 1), (1.95, 4.6, 34, 0)):
        zz = z - 18 * (t - t0); jobs += [(zz + .02, 'Shock_Ring', 0, t - t0 - .05, x, 'storm', {}), (zz + .01, 'Bolt_Strike', look, t - t0, x, 'storm', dict(size=1.7)), (zz, 'Spark_Burst', look, t - t0 - .05, x, 'storm', dict(up=.6))]
        if .15 < t - t0 < 1.1: jobs.append((zz - .1, 'Shock_Ball', 0, t, x, 'blue', dict(up=1.6, size=1.5)))
    for z, name, look, s, x, paint, k in sorted(jobs, key=lambda j: -j[0]): R.put(im, name, look, s, x, z, paint, **k)
    R.link(im, (610, 372, 105), (-40, 190 - 20 * t, 60), t, 'teal', .8)


def fire(im, t):
    """Explosions ahead, burning ground next to the road."""
    R = Road(); jobs = []
    for x, z in ((-5.2, 22), (-4.6, 29), (5.6, 35), (-5.2, 43), (5., 49)): zz = z - 19 * t; jobs += [(zz + .1, 'Fire_Glow', 0, t + x, x, 'fire', {}), (zz, 'Flame', int(x > 0), t + x * x, x, 'fire', {}), (zz - .1, 'Embers', 0, t + x, x, 'fire', dict(size=.9, up=.6))]
    for t0, x, z in ((.05, 3.9, 32), (.65, -3.8, 38), (1.2, 4.2, 38), (1.65, -4, 36)):
        zz = z - 19 * (t - t0); jobs += [(zz, 'Boom', int(x > 0), t - t0, x, 'boom', dict(up=1.5, size=.85)), (zz - .1, 'Spark_Burst', 1, t - t0, x, 'spark', dict(up=1.5, size=1.6)), (zz + .1, 'Smoke_Puff', 0, t - t0 - .42, x + .5, 'soot', dict(up=2.6, size=1.2))]
    for z, name, look, s, x, paint, k in sorted(jobs, key=lambda j: -j[0]): R.put(im, name, look, s, x, z, paint, **k)


def boost(im, t):
    """Flames out of both pipes, sparks where a wheel scrapes."""
    for x, turn in ((596, 1.9), (700, 1.25)): put(im, 'Flame_Jet', 0, t + x, x, 525, 60, 'gas' if t > .75 else 'fire', turn=turn, squash=.9)
    put(im, 'Spark_Spray', 0, t, 745, 560, 95, 'spark', turn=.35); put(im, 'Spark_Spray', 0, t + .3, 548, 555, 95, 'spark', turn=.35, flip=True)


def fridge(im, t):
    """Frankenfridge's attack: a strike at 0.55 s with three flashes, then sparks around him, and cold air at his feet."""
    k = 20.5; s = t - .55
    for i, (x, y, w) in enumerate(((330, 668, 1.35), (560, 676, 1.2), (900, 674, 1.3), (740, 682, 1.1))): put(im, 'Fog_Creep', 0, t + i * .7, x, y, k * w, 'cold', solid=min(1, .35 + max(s, 0) * 1.2), flip=i % 2 > 0)
    if s > -.02:
        for i, late in enumerate((0, .16, .34)): put(im, 'Bolt_Strike', i % 2, s - late, 852, 158, k * (1.3, 1.1, 1.2)[i], 'storm')
        put(im, 'Spark_Burst', 0, s, 852, 158, k * 3, 'storm'); put(im, 'Spark_Burst', 1, s - .34, 852, 158, k * 3, 'gold')
    if .1 < s < 1.7:
        for i, (x, y, w) in enumerate(((835, 215, 2.2), (640, 330, 6.4), (640, 150, 4.2), (805, 610, 2.6))): put(im, 'Shock_Ball', 0, t + i * .21, x, y, k * w * min(1, (1.7 - s) * 5), 'storm' if i % 2 else 'blue')
    for i in range(5): put(im, 'Twinkle', i % 2, (t - .8 - i * .27) % 1.6, 560 + 97 * i % 330, 130 + 173 * i % 380, k * 2.4, 'gold')


def door(im, t):
    """The door is open: cold air pours over the sill and spreads on the road."""
    k = 21
    for i, (x, y, w) in enumerate(((430, 655, 1.5), (650, 668, 1.2), (830, 650, 1.0))): put(im, 'Fog_Creep', 0, t + i * .9, x, y, k * w, 'cold', flip=i == 1)
    put(im, 'Cold_Breath', 0, t, 545, 415, k * 1.55, 'cold', turn=.95); put(im, 'Cold_Breath', 0, t + .7, 600, 425, k * 1.3, 'cold', turn=.6)


def out_cold(im, t):
    """Any knocked-out tower: smoke, a spark now and then."""
    k = 21
    put(im, 'Smoke_Column', 0, t, 610, 175, k * 1.9, 'soot'); put(im, 'Smoke_Column', 0, t + .5, 445, 420, k * 1.1, 'smoke')
    for i in range(4): put(im, 'Spark_Burst', i % 2, (t - i * .43) % 1.7, 470 + 150 * i % 260, 200 + 130 * i % 330, k * 2.2, 'gold'); put(im, 'Smoke_Puff', i % 2, (t - i * .43 - .1) % 1.7, 470 + 150 * i % 260, 200 + 130 * i % 330, k * 1.3, 'smoke')


def far():
    """Real size on a 1920 x 1080 screen, cut out around the strip. Every strip 8, 16, 32 and 64 m in front of the camera."""
    back = footage(20.2, .1, 1920, 1080)[0]; w, h = 380, 250; R = Road(1920); names = ('Bolt_Strike', 'Shock_Ring', 'Shock_Ball', 'Boom', 'Flame', 'Smoke_Puff', 'Fog_Creep', 'Spark_Burst'); im = np.zeros((h * len(names), w * 4, 3), np.uint8)
    for j, name in enumerate(names):
        for i, z in enumerate((8, 16, 32, 64)):
            b = back.copy(); r = ROW[name]; x = 4.2; up = {'Shock_Ball': 1.1, 'Boom': 1.8, 'Smoke_Puff': 1.2, 'Spark_Burst': 1.}.get(name, 0); R.put(b, name, 0, {'Bolt_Strike': .11, 'Shock_Ring': .25, 'Boom': .2, 'Smoke_Puff': .28, 'Spark_Burst': .14}.get(name, .4), x, z, PAINT[name], up=up)
            px = R.f / z; cx, cy = int(R.mx + x * px), int(R.my + (R.high - up - (1.6 if r['Facing'] == 'Upright' else 0)) * px); x0, y0 = np.clip(cx - w // 2, 0, 1920 - w), np.clip(cy - h // 2, 0, 1080 - h); im[j * h:j * h + h, i * w:i * w + w] = b[y0:y0 + h, x0:x0 + w]
    p = Image.fromarray(im); d = ImageDraw.Draw(p)
    for j, name in enumerate(names):
        for i, z in enumerate((8, 16, 32, 64)): d.rectangle((i * w, j * h, i * w + w, j * h + h), outline='#1D2438', width=2); d.text((i * w + 10, j * h + h - 8), f'{name.replace("_", " ")}  {z} m'.upper(), font=FONT(14), fill='#FFF3DC', stroke_width=3, stroke_fill='#1D2438', anchor='ls')
    p.save(os.path.join(OUT, 'from-the-driver.jpg'), quality=64)


CLOSE = dict(lightning=('Bolt_Link', 'Bolt_Strike', 'Shock_Ball', 'Shock_Ring'), fire=('Boom', 'Flame', 'Flame_Jet', 'Embers'), smoke=('Fog_Creep', 'Cold_Breath', 'Smoke_Puff', 'Smoke_Column'), sparks=('Spark_Burst', 'Spark_Spray', 'Twinkle', 'Fire_Glow'))


def close(family):
    """A row for every strip, four moments of its life in each."""
    w, h = 480, 340; im = np.zeros((h * 4, w * 4, 3), np.uint8)
    for j, name in enumerate(CLOSE[family]):
        r = ROW[name]; n = int(r['FramesPerLook']); im[j * h:j * h + h] = GROUND[name]
        for i in range(4): middle(im, name, i % int(r['Looks']), (n * ((.04, .25, .5, .75)[i]) // 1 + .5) / float(r['Fps']), (i * w, j * h, w, h - 26), PAINT[name])
    p = Image.fromarray(im); d = ImageDraw.Draw(p)
    for j, name in enumerate(CLOSE[family]): d.line((0, j * h, w * 4, j * h), fill='#1D2438', width=4); d.text((16, j * h + h - 14), name.replace('_', ' ').upper(), font=FONT(20), fill='#FFF3DC', stroke_width=3, stroke_fill='#1D2438', anchor='ls')
    p.save(os.path.join(OUT, f'close-{family}.jpg'), quality=86)


COAST, STREET = ('merged-towers/frankenfridge/renders/before-after.jpg', (0, 824, 1274, 1541)), ('merged-towers/frankenfridge/renders/street.jpg', (0, 50, 1600, 950))
SCENES = dict(storm=(storm, 19.9, 2.5), fire=(fire, 20.6, 2.4), boost=(boost, 24.05, 1.5), fridge=(fridge, COAST, 2.8), door=(door, STREET, 2.4), out=(out_cold, STREET, 2.4))


def scene(name, only=None):
    draw, where, seconds = SCENES[name]; n = int(seconds * FPS); back = footage(where, seconds)[:n] if not isinstance(where, tuple) else [still(*where)] * n; out = []
    for i in range(len(back)) if only is None else [int(only * FPS)]: im = back[i].copy(); draw(im, i / FPS); out.append(im)
    return out


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); what = sys.argv[1]
    with Pool() as p:
        if what == 'sheet': write('all-strips.mp4', p.imap(sheet_frame, range(FPS * 7), 4), 1920, 1080)
        if what == 'film': write('in-the-game.mp4', (f for s in p.imap(scene, SCENES) for f in s), 1280, 720, 24)
        if what == 'stills':
            for n, t in dict(storm=1.2, fire=.9, boost=.4, fridge=.95, door=1., out=.6).items(): Image.fromarray(scene(n, t)[0]).save(os.path.join(OUT, f'in-the-game-{n}.jpg'), quality=84)
        if what == 'close': p.map(close, CLOSE)
        if what == 'far': far()
        if what == 'try':
            for a in sys.argv[3:]: n, t = a.split('@'); Image.fromarray(scene(n, float(t))[0]).save(f'{sys.argv[2]}/{n}-{t}.jpg', quality=90)
