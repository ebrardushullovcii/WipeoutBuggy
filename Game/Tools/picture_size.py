"""Brings a picture to a size that Unreal can compress. Needs neither Unreal nor any other package.

Graphics cards keep compressed pictures in blocks of 4 x 4 dots. Unreal doesn't compress a picture whose width or height isn't a multiple of 4,
and says nothing: a gamepad of 1040 x 722 takes four times the memory because of two rows. So such a picture gets one to three rows and columns more,
all on the left and top. Slate draws just the original rectangle. Its own dots stay exactly as they are. Letting Unreal stretch it instead draws thin dark lines along every edge.
"""
import csv, os, struct, zlib

MOST = .01  # A picture that would grow by more than this is small, and a small picture saves nothing worth its shift.


def _chunks(data):
    at = 8
    while at + 8 <= len(data):
        n, kind = struct.unpack('>I4s', data[at:at + 8])
        yield kind, data[at + 8:at + 8 + n]
        at += 12 + n


def missing(path):
    """How many columns and rows a PNG needs until both are multiples of 4. None when it needs none, or can't get them."""
    with open(path, 'rb') as f: head = f.read(29)
    if len(head) < 29 or head[:8] != b'\x89PNG\r\n\x1a\n': return None
    w, h, depth, colours, _, _, laced = struct.unpack('>IIBBBBB', head[16:29])
    more = -w % 4, -h % 4
    if more == (0, 0) or depth != 8 or colours not in (2, 6) or laced or more[0] > w * MOST or more[1] > h * MOST: return None
    return more


def add_dots(path, to):
    """Leading zeroes leave every PNG filter's neighbours unchanged, including on the first row.
    Trailing zeroes would copy a predictor, which can smear an opaque edge into the next row.
    """
    with open(path, 'rb') as f: data = f.read()
    x, y = missing(path); parts = list(_chunks(data)); head = parts[0][1]
    w, h = struct.unpack('>II', head[:8]); dot = 4 if head[9] == 6 else 3
    raw = zlib.decompress(b''.join(d for k, d in parts if k == b'IDAT')); step = 1 + w * dot
    rows = [bytes(1 + (w + x) * dot)] * y
    for r in range(h):
        row = raw[r * step:(r + 1) * step]
        rows.append(row[:1] + bytes(x * dot) + row[1:])
    new = lambda kind, d: struct.pack('>I', len(d)) + kind + d + struct.pack('>I', zlib.crc32(kind + d))
    out, done = [data[:8]], False
    for kind, d in parts:
        if kind == b'IHDR': d = struct.pack('>II', w + x, h + y) + d[8:]
        elif kind == b'IDAT':
            if done: continue
            d, done = zlib.compress(b''.join(rows), 6), True
        out.append(new(kind, d))
    with open(to, 'wb') as f: f.write(b''.join(out))


def save_sizes(path, updates):
    """Each import knows only its own pictures. Keep the other stages' sizes intact."""
    if not updates: return
    old = {}
    if os.path.isfile(path):
        with open(path, encoding='utf8', newline='') as f:
            for name, w, h in csv.reader(f): old[name] = (int(w), int(h))
    sizes = dict(old)
    for name, size in updates.items():
        if size: sizes[name] = size
        else: sizes.pop(name, None)
    if sizes == old: return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + '.new', 'w', encoding='utf8', newline='') as f:
        csv.writer(f, lineterminator='\n').writerows((name, *sizes[name]) for name in sorted(sizes))
    os.replace(path + '.new', path)
