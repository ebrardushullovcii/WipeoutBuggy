"""Plays the finished strips over the game's own pictures, with the same sums as ../../strip.hlsl."""
import csv, os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROW = {r['Name']: r for r in csv.DictReader(open(os.path.join(HERE, '..', 'strips.csv')))}
TO_LIN = np.where(np.arange(256) <= 10, np.arange(256) / 255 / 12.92, ((np.arange(256) / 255 + .055) / 1.055) ** 2.4).astype(np.float32)
_x = np.linspace(0, 1, 4096); TO_SCREEN = (np.where(_x <= .0031308, _x * 12.92, 1.055 * np.maximum(_x, 1e-9) ** (1 / 2.4) - .055) * 255 + .5).astype(np.uint8)
rgb = lambda h: TO_LIN[[int(h[i:i + 2], 16) for i in (0, 2, 4)]]
# Main and Bright as seen on screen, Shade as the multiplier the material wants, Glow.
LOOK = dict(
    storm=('8F70FF', 'FFFFFF', (.30, .25, .60), 1.), blue=('38B6FF', 'FFFFFF', (.25, .35, .60), 1.), gold=('FFB521', 'FFFBE0', (.75, .35, .10), 1.), teal=('1CCDB6', 'FFFFFF', (.30, .40, .45), 1.), red=('FF4C38', 'FFF4EA', (.50, .20, .25), 1.),
    cold=('B4E0F7', 'FFFFFF', (.42, .60, .80), 0.), steam=('E9EEF0', 'FFFFFF', (.55, .62, .70), 0.), smoke=('C6BFBA', 'FFFAF2', (.34, .33, .42), 0.), soot=('6A6270', 'A79EAC', (.30, .30, .36), 0.), dust=('D9A06A', 'F7DDB4', (.45, .38, .34), 0.),
    fire=('FF5B12', 'FFD63C', (.62, .22, .30), .8), gas=('2F70FF', 'B4EAFF', (.30, .35, .60), .8), boom=('FF6A14', 'FFE14E', (.10, .52, 11.), .8), spark=('FFA21C', 'FFF6C8', (.75, .35, .20), 1.))
_sheet = {}


def cell(name, look, seconds):
    """The picture at that moment, or None when it's over."""
    r = ROW[name]; n = int(r['FramesPerLook']); f = int(np.floor(seconds * float(r['Fps']) + 1e-6))
    if r['Loop'] == 'True': f %= n
    if not 0 <= f < n: return None
    if name not in _sheet: _sheet[name] = np.asarray(Image.open(os.path.join(HERE, '..', 'strips', name + '.png')))
    s = _sheet[name]; c, ro = int(r['Columns']), int(r['Rows']); h, w = s.shape[0] // ro, s.shape[1] // c; k = look * n + f; return s[k // c * h:k // c * h + h, k % c * w:k % c * w + w]


def light(t, paint):
    """strip.hlsl: (emissive, opacity), in linear light."""
    m, b, shade, glow = LOOK[paint]; m, b, shade = rgb(m), rgb(b), np.array(shade, np.float32); t = t.astype(np.float32) / 255; l = np.clip(t[..., :1] * 1.15, 0, 1); a = t[..., 3:]
    body = m * (shade + (1 - shade) * l); low = (m + (b - m) * .55) * .82; top = low + (b - low) * l; return (body + (top - body) * t[..., 1:2]) * a + m * t[..., 2:3] * glow, a


def put(im, name, look, seconds, x, y, px, paint, flip=False, turn=0., squash=1., solid=1.):
    """im: uint8 picture, changed in place. The strip's pivot goes to x, y. px: pixels per metre there. turn: radians, clockwise."""
    t = cell(name, look, seconds)
    if t is None or px <= 0: return
    r = ROW[name]; W, H = float(r['CellWidthM']) * px, float(r['CellHeightM']) * px * squash; u, v = float(r['PivotU']), float(r['PivotV']); col, a = light(t, paint); o = np.dstack([col, a]) * solid
    while o.shape[1] > 2 * W and o.shape[1] > 8 and o.shape[0] > 8: o = (o[::2, ::2] + o[1::2, ::2] + o[::2, 1::2] + o[1::2, 1::2]) / 4               # like mips
    h, w = o.shape[:2]; sx, sy = W / w * (-1 if flip else 1), H / h; c, s = np.cos(turn), np.sin(turn); A = np.array([[c * sx, -s * sy], [s * sx, c * sy]]); b = np.array([x, y]) - A @ [u * w, v * h]
    P = np.array([A @ q + b for q in ((0, 0), (w, 0), (0, h), (w, h))]); (x0, y0), (x1, y1) = np.floor(P.min(0)).astype(int), np.ceil(P.max(0)).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, im.shape[1]), min(y1, im.shape[0])
    if x1 <= x0 or y1 <= y0: return
    B = np.linalg.inv(A); c0 = B @ (np.array([x0 + .5, y0 + .5]) - b); M = (B[0, 0], B[0, 1], c0[0] - .5 * (B[0, 0] + B[0, 1]), B[1, 0], B[1, 1], c0[1] - .5 * (B[1, 0] + B[1, 1]))
    o = np.stack([np.asarray(Image.fromarray(o[..., k]).transform((x1 - x0, y1 - y0), Image.AFFINE, M, Image.BILINEAR)) for k in range(4)], 2)
    under = im[y0:y1, x0:x1]; im[y0:y1, x0:x1] = TO_SCREEN[(np.clip(TO_LIN[under] * (1 - o[..., 3:]) + o[..., :3], 0, 1) * 4095 + .5).astype(np.uint16)]
