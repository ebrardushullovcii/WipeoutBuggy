"""Moves the strips over real pictures of the game. Uses the finished PNGs and does the same sums as ../../strip.hlsl.

  python preview.py film      the-strips-in-motion.mp4, in renders
  python preview.py sheet     every strip next to the others, moving
  python preview.py stills    pictures for the README
Needs NumPy, OpenCV and ffmpeg. The background film is art/playtests/01-driving/driving.mp4, recorded in Unreal."""
import csv, os, subprocess, sys
import cv2, numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.join(HERE, '..', '..', '..'); OUT = os.path.join(HERE, '..', 'renders')
ROW = {r['Name']: r for r in csv.DictReader(open(os.path.join(HERE, '..', 'strips.csv')))}
SHEET = {}
# Main color and bright color as on screen (sRGB). Shade is what the main color is multiplied with in the shadow (linear).
WATER, EARTH, PALE = (.10, .24, .40), (.30, .24, .20), (.45, .55, .62)
LOOK = {
    'sea':   ('45BDF0', WATER, 'FFFFFF'), 'river': ('86E6EC', (.12, .38, .45), 'FFFFFF'), 'lake': ('5FD0C4', (.10, .30, .34), 'FFFFFF'), 'slush': ('58BDF4', (.10, .22, .50), 'FFFFFF'),
    'foam':  ('BFE9F0', PALE, 'FFFFFF'), 'mist': ('E9F8FA', PALE, 'FFFFFF'), 'soap': ('BDF3F2', (.25, .5, .8), 'FFFFFF'), 'mud': ('8F5535', (.16, .13, .11), 'E8C6A2'), 'road': ('D98C48', EARTH, 'F2C58E'),
    'sand':  ('F3D09A', (.5, .42, .34), 'FFF0D2'), 'red': ('DD7A4B', (.38, .30, .26), 'FFC9A0'), 'gum': ('FF7DB8', (.45, .12, .30), 'FFFFFF'), 'cream': ('FFF3CF', (.6, .5, .36), 'FFFFFF')}


def linear(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def screen(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def rgb(h): return linear(np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255)


def cell(name, look, seconds, once=False):
    r = ROW[name]; n = int(r['FramesPerLook']); f = int(seconds * float(r['Fps']))
    if r['Loop'] == 'True' and not once: f %= n
    if f < 0 or f >= n: return None
    if name not in SHEET: SHEET[name] = cv2.cvtColor(cv2.imread(os.path.join(HERE, '..', 'strips', name + '.png'), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
    s = SHEET[name]; c, ro = int(r['Columns']), int(r['Rows']); h, w = s.shape[0] // ro, s.shape[1] // c; k = look * n + f
    return s[k // c * h:k // c * h + h, k % c * w:k % c * w + w]


def color(t, look):
    """The same as ../../strip.hlsl, in linear light like in the game, then turned into what the screen shows."""
    main, shade, bright = LOOK[look]; main, bright, shade = rgb(main), rgb(bright), np.array(shade); l = np.clip(t[..., :1] * 1.15, 0, 1)
    body = main * (shade + (1 - shade) * l); low = (main + (bright - main) * .55) * .82; top = low + (bright - low) * l
    return screen(body + (top - body) * t[..., 1:2]).astype(np.float32)


def put(im, name, look, seconds, x, y, px, paint, flip=False, alpha=1., turn=0., squash=1., once=False, clear=0.):
    """Pivot at x, y. px: pixels per meter there."""
    t = cell(name, look, seconds, once)
    if t is None or px <= 0: return
    r = ROW[name]; W, H = float(r['CellWidthM']) * px, float(r['CellHeightM']) * px * squash; u = [float(v) for v in r['PivotU'].split('|')][look]; v = float(r['PivotV'])
    h, w = t.shape[:2]; pre = np.dstack([color(t, paint) * t[..., 3:], t[..., 3:] * (1 - clear * (1 - t[..., 2:3]))]); pre[..., :3] *= pre[..., 3:] / np.maximum(t[..., 3:], 1e-4)
    # Smaller first, so far ones don't flicker, like mips.
    while w > 2.0 * W and w > 8: pre = cv2.resize(pre, (w // 2, h // 2), interpolation=cv2.INTER_AREA); h, w = pre.shape[:2]
    sx, sy = W / w * (-1 if flip else 1), H / h; c, s = np.cos(turn), np.sin(turn); A = np.array([[c * sx, -s * sy], [s * sx, c * sy]]); b = np.array([x, y]) - A @ [u * w, v * h]
    P = np.array([A @ q + b for q in ((0, 0), (w, 0), (0, h), (w, h))]); x0, y0 = np.floor(P.min(0)).astype(int); x1, y1 = np.ceil(P.max(0)).astype(int)
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, im.shape[1]), min(y1, im.shape[0])
    if x1 <= x0 or y1 <= y0: return
    M = np.c_[A, b - [x0, y0]].astype(np.float32); o = cv2.warpAffine(pre, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR) * alpha
    im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - o[..., 3:]) + o[..., :3]


class Road:
    """The camera behind the car, measured in the film: the ground 5.3 m ahead is the car's rear axle."""
    def __init__(s, w=1920, middle=.5, horizon=326 / 1080, high=3.27, focal=.5): s.w = w; s.mx = middle * w; s.my = horizon * w * 9 / 16; s.high = high; s.f = focal * w
    def at(s, x, z, up=0.): k = s.f / z; return s.mx + x * k, s.my + (s.high - up) * k, k
    def put(s, im, name, look, sec, x, z, size, paint, up=0., flat=False, **k):
        if z < 2.2: return
        a, b, px = s.at(x, z, up); near = np.clip((z - 2.5) / 2, 0, 1)
        put(im, name, look, sec, a, b, px * size, paint, alpha=k.pop('alpha', 1.) * near, squash=s.high / z if flat else 1., **k)


def film_frames(start, seconds, w, fps=30):
    h = w * 9 // 16; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', os.path.join(ART, 'playtests/01-driving/driving.mp4'), '-t', str(seconds), '-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3: break
        yield np.frombuffer(b, np.uint8).reshape(h, w, 3).astype(np.float32) / 255
    p.stdout.close(); p.wait()


def river(im, t, w, v=14.):
    """Driving through the river: spray at the wheels, shots that land left and right."""
    R = Road(w); jobs = []
    for t0, x, z, look, size in ((-.2, 4.6, 26, 0, 1.3), (.25, -4.5, 24, 1, 1.2), (.7, 3.8, 30, 0, 1.1), (1.05, -5, 32, 0, 1.3), (1.5, 4.8, 27, 1, 1.3), (1.9, -3.9, 27, 0, 1.1), (2.3, 5, 24, 0, 1.2), (2.6, -4.6, 26, 1, 1.2)):
        zz = z - v * (t - t0); jobs += [(zz + .01, 'Water_Ring', 0, t - t0 - .05, x, size * 1.25, 'river', dict(flat=True)), (zz, 'Water_Splash', look, t - t0, x, size, 'river', {})]
    for j in sorted(jobs, key=lambda j: -j[0]): R.put(im, j[1], j[2], j[3], j[4], j[0], j[5], j[6], **j[7])
    R.put(im, 'Water_Spray', 0, t, 1.02, 5.2, .52, 'river'); R.put(im, 'Water_Spray', 0, t + .31, -1.02, 5.2, .52, 'river', flip=True)


def road(im, t, w, v=19.5):
    """On the road: dust and mud behind the wheels, slush and foam ahead."""
    R = Road(w, horizon=.335); jobs = []
    for t0, x, z, name, look, size, paint in ((-.1, 3.0, 24, 'Slush_Splat', 0, 1., 'slush'), (.4, -3.2, 24, 'Foam_Pop', 0, 1., 'foam'), (.85, 2.8, 23, 'Slush_Splat', 1, 1., 'slush'), (1.35, -3., 24, 'Foam_Pop', 1, 1., 'foam'), (1.8, 2.8, 22, 'Slush_Splat', 0, 1., 'slush')):
        zz = z - v * (t - t0); jobs.append((zz, name, look, t - t0, x, size, paint, {}))
        if name == 'Slush_Splat': jobs.append((zz + .01, 'Puddle', look, min(t - t0, .37), x, size * .9, paint, dict(flat=True, alpha=float(np.clip((zz - 6) / 5, 0, 1)))))
    for i in range(int(t / .16) + 1):   # kicked up at the wheels, then left behind
        for s in (-1, 1):
            t0 = i * .16 + (s > 0) * .08; a = t - t0
            if a >= 0: jobs.append((5.6 - 1.2 * a, 'Sand_Kick', 1, a * 1.35, s * .98, .40, 'road', dict(alpha=.8)))
            if a >= 0 and i % 3 == 0: jobs.append((5.55 - 1.2 * a, 'Mud_Kick', 0, a * 1.3, s * 1.0, .30, 'mud', dict(flip=s < 0)))
    for j in sorted(jobs, key=lambda j: -j[0]): R.put(im, j[1], j[2], j[3], j[4], j[0], j[5], j[6], **j[7])


def loop(t, every, late=0.): return (t - late) % every


def picture(path, w):
    a = cv2.cvtColor(cv2.imread(os.path.join(ART, path)), cv2.COLOR_BGR2RGB); h = w * 9 // 16; k = w / a.shape[1]; a = cv2.resize(a, (w, int(a.shape[0] * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); y = (a.shape[0] - h) // 2
    return np.clip(a[y:y + h].astype(np.float32) / 255, 0, 1)


def dam(im, t, w):
    """The bursting dam: where two jets hit the lake, and the car on its board."""
    k = w / 1600
    for i, (x, y, s) in enumerate(((178, 560, 34), (1560, 668, 46))):
        for q in (0, .45): put(im, 'Water_Ring', 0, loop(t, .9, q + i * .23), x * k, (y + .1 * s) * k, s * k * 1.7, 'lake', squash=.28)
        for q in (0, .5): put(im, 'Water_Mist', 0, loop(t, 1.0, q + i * .31), x * k, y * k, s * k * 1.5, 'mist', flip=q > 0, alpha=.9)
        for q in (0, .4): put(im, 'Water_Splash', int(q > 0), loop(t, .8, q + i * .17), x * k, y * k, s * k * (1.1 - q * .5), 'lake')
    put(im, 'Water_Spray', 0, t + .3, 672 * k, 800 * k, 58 * k, 'lake', flip=True)


def dunes(im, t, w):
    k = w / 1600
    for i in range(int(t / .13) + 1):
        for j, (x, y, s) in enumerate(((660, 690, 62), (985, 800, 70))): put(im, 'Sand_Kick', i % 2, (t - i * .13 - j * .06) * 1.2, (x - 26 * (t - i * .13)) * k, y * k, s * k * .85, 'red', flip=True, alpha=.85)


def flood(im, t, w):
    """The edge of a flood on the plaza of Redwater, two rows of the same strip."""
    k = w / 1600
    for y, s, off, late in ((618, 21, -120, .4), (650, 30, -300, 0)):
        for i in range(-1, 12): put(im, 'Foam_Front', 0, t + late, (off + i * 8 * s + 4 * s) * k, (y + 10 * t) * k, s * k, 'foam', flip=late > 0)
    for i in range(5): put(im, 'Bubble', i % 2, t + i * .2, (300 + 260 * i + 14 * np.sin(2 * t + i)) * k, (600 - 60 * loop(t, 3, i * .5)) * k, 44 * k * (1 - .1 * i), 'soap', alpha=min(1, 2 * loop(t, 3, i * .5), 2 * (3 - loop(t, 3, i * .5))))


def slushie(im, t, w):
    k = w / 1600; R = np.random.default_rng(4)
    for i in range(46):   # lumps on their way, then where they land
        T = loop(t, 1.2, i * 1.2 / 46); a = T / .62; x1, y1 = R.uniform(690, 1240), R.uniform(705, 800); x0, y0 = 590, 370
        if a <= 1: put(im, 'Slush_Bits', i % 4, t + i * .1, (x0 + (x1 - x0) * a) * k, (y0 + (y1 - y0) * a - 210 * a * (1 - a)) * k, R.uniform(70, 105) * k, 'slush')
        elif i % 3 == 0: put(im, 'Slush_Splat', i % 2, T - .62, x1 * k, y1 * k, 34 * k, 'slush')


def write(path, frames, w, h, fps=30, crf=21):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{w}x{h}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', str(crf), '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write((np.clip(f, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()


STILL = {'dam': ('map-dam/pieces/dam-burst/renders/cracks-from-the-car.jpg', dam), 'dunes': ('map-redwater/renders/02-dunes.png', dunes), 'flood': ('map-redwater/renders/look-plaza.jpg', flood), 'slushie': ('merged-towers/slushie-machine/renders/on-the-coast.jpg', slushie)}
DRIVE = {'river': (30.25, 3.2, river), 'road': (1.75, 2.4, road)}


def shot(name, w, t=None):
    """A whole scene, or with t only that moment."""
    if name in DRIVE:
        start, long, f = DRIVE[name]
        for i, im in enumerate(film_frames(start if t is None else start + t, long if t is None else .05, w)): im = im.copy(); f(im, i / 30 if t is None else t, w); yield im
    else:
        path, f = STILL[name]; bg = picture(path, w)
        for i in range(84) if t is None else [0]: im = bg.copy(); f(im, .5 + i / 30 if t is None else t, w); yield im


PAINT = dict(Water_Splash='sea', Water_Spray='river', Water_Drops='sea', Water_Jet='sea', Water_Ring='lake', Water_Mist='mist', Puddle='gum', Slush_Splat='slush', Slush_Bits='slush', Foam_Pop='foam', Foam_Front='foam', Foam_Patch='foam', Bubble='soap', Bubble_Pop='soap', Mud_Kick='mud', Sand_Kick='sand')


def sheet_frames(seconds=5., S=270):
    """Every look of every strip in a box of its own."""
    B = [(n, l) for n in ROW for l in range(int(ROW[n]['Looks']))]; cols = 7; wide = {'Foam_Front': 2}; place = []; x = y = 0
    for n, l in B:
        c = wide.get(n, 1)
        if x + c > cols: x = 0; y += 1
        place.append((n, l, x, y, c)); x += c
    H = (y + 1) * S; bg = np.empty((H, cols * S, 3), np.float32); bg[:] = np.array([.33, .42, .38]) * .94
    for n, l, x, y, c in place: bg[y * S:y * S + S, x * S:(x + c) * S] = np.array([.33, .42, .38]) * (1.06 if (x + y) % 2 else .94)
    words = np.zeros((H, cols * S), np.uint8)
    for n, l, x, y, c in place: cv2.putText(words, n.replace('_', ' ') + (f' {l + 1}' if int(ROW[n]['Looks']) > 1 else ''), (x * S + 9, y * S + 21), cv2.FONT_HERSHEY_SIMPLEX, .5, 255, 1, cv2.LINE_AA)
    words = words[..., None].astype(np.float32) / 255
    for i in range(int(seconds * 30)):
        im = bg.copy(); t = i / 30
        for n, l, x, y, c in place:
            r = ROW[n]; w, h = float(r['CellWidthM']), float(r['CellHeightM']); long = int(r['FramesPerLook']) / float(r['Fps']); box = im[y * S:y * S + S, x * S:(x + c) * S]
            px = min(c * S / w, S / h) * .96; s = t if r['Loop'] == 'True' else (t + (x * .37 + y * .23)) % (long + .15); u = float(r['PivotU'].split('|')[l]); X = c * S / 2 + (u - .5) * w * px; Y = S * .02 + float(r['PivotV']) * h * px + (S * .96 - h * px) * .6
            put(box, n, l, s, X, Y, px, PAINT[n])
        yield im * (1 - words) + words


def frame(n, look, f, S, wide=1, paint=None):
    """One frame in a box."""
    r = ROW[n]; im = np.empty((S, S * wide, 3), np.float32); im[:] = [.33, .42, .38]; w, h = float(r['CellWidthM']), float(r['CellHeightM']); px = min(S * wide / w, S / h) * .97; u = float(r['PivotU'].split('|')[look])
    put(im, n, look, (f + .5) / float(r['Fps']), S * wide / 2 + (u - .5) * w * px, S / 2 + (float(r['PivotV']) - .5) * h * px, px, paint or PAINT[n]); return im


def label(im, text, x=10, y=24, size=.6):
    a = (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)
    cv2.putText(a, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, size, (255, 255, 255), 1, cv2.LINE_AA)
    return a.astype(np.float32) / 255


def overview(S=190):
    """Five moments of each strip."""
    out = []
    for n, r in ROW.items():
        N = int(r['FramesPerLook']); L = int(r['Looks']); wide = 2 if n == 'Foam_Front' else 1; c = 5 if wide == 1 else 3; F = [round((i + .6) * N / (c + .6)) for i in range(c)]
        row = np.hstack([frame(n, i % L if n in ('Water_Drops', 'Slush_Bits') else 0 if i < 3 or L == 1 else 1, f, S, wide) for i, f in enumerate(F)])[:, :S * 5]
        out.append(label(np.pad(row, ((0, 4), (0, 5 * S + 6 - row.shape[1]), (0, 0)), constant_values=.2), n.replace('_', ' ')))
    return np.vstack([np.hstack(out[i:i + 2]) for i in range(0, len(out), 2)])


def closeups(S=420):
    pick = (('Water_Splash', 0, 5, 'sea'), ('Water_Spray', 1, 6, 'sea'), ('Slush_Splat', 1, 5, 'slush'), ('Foam_Pop', 0, 5, 'foam'), ('Mud_Kick', 1, 6, 'mud'), ('Sand_Kick', 0, 7, 'sand'), ('Bubble_Pop', 0, 2, 'soap'), ('Water_Mist', 0, 7, 'mist'))
    a = [label(frame(n, l, f, S, 1, p), n.replace('_', ' '), 14, 32, .8) for n, l, f, p in pick]; return np.vstack([np.hstack(a[:4]), np.hstack(a[4:])])


def distance(w=1600):
    """10, 20, 40 and 80 m ahead of the camera, at the sizes the game would use."""
    im = next(film_frames(*DRIVE['river'][:1], .05, w)).copy(); R = Road(w)
    for z, x in ((80, 0.), (40, 0.), (20, 0.), (10, 0.)):
        for i, (n, l, t, p) in enumerate((('Slush_Splat', 0, .3, 'slush'), ('Water_Splash', 0, .3, 'river'), ('Foam_Pop', 0, .3, 'foam'), ('Mud_Kick', 1, .3, 'mud'))): R.put(im, n, l, t, (-1.5 + i) * z * .28 + (z == 10) * (.6 if i > 1 else -.6), z, 1., p)
        im = label(im, f'{z} m', 12, int(R.at(0, z)[1]) + 6, .7)
    return im


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); what = sys.argv[1]
    save = lambda n, im, q=88: cv2.imwrite(os.path.join(OUT, n + '.jpg'), cv2.cvtColor((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, q])
    if what == 'film': write(os.path.join(OUT, 'in-the-game.mp4'), (f for n in ('river', 'road', 'slushie', 'dam', 'dunes', 'flood') for f in shot(n, 1280)), 1280, 720, crf=23)
    if what == 'sheet':
        g = sheet_frames(); h, w = next(g).shape[:2]; write(os.path.join(OUT, 'all-strips.mp4'), sheet_frames(), w, h, crf=22)
    if what == 'stills':
        for n, t in (('river', 1.15), ('road', 1.35), ('slushie', 1.5), ('dam', 1.3), ('dunes', 1.4), ('flood', 1.)):
            if len(sys.argv) < 3 or n in sys.argv[2:]: save('in-the-game-' + n, [*shot(n, 1600, t)][0])
        for n, f in (('overview', overview), ('closeups', closeups), ('distance', distance)):
            if len(sys.argv) < 3 or n in sys.argv[2:]: save(n, f(), 84)
