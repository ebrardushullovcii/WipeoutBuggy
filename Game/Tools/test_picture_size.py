import struct, tempfile, unittest, zlib
from pathlib import Path

from picture_size import add_dots, missing, save_sizes


def png(w, h, rows=None, colours=6, laced=0):
    part = lambda kind, d: struct.pack('>I', len(d)) + kind + d + struct.pack('>I', zlib.crc32(kind + d))
    return b'\x89PNG\r\n\x1a\n' + part(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, colours, 0, 0, laced)) + part(b'IDAT', zlib.compress(rows or b'')) + part(b'IEND', b'')


def dots(data):
    """Every dot of an RGBA picture, worked out the way the PNG standard says."""
    w, h = struct.unpack('>II', data[16:24]); at = data.index(b'IDAT'); n = struct.unpack('>I', data[at - 4:at])[0]
    raw, up, out = zlib.decompress(data[at + 4:at + 4 + n]), bytes(w * 4), []
    for r in range(h):
        kind, row = raw[r * (w * 4 + 1)], bytearray(raw[r * (w * 4 + 1) + 1:(r + 1) * (w * 4 + 1)])
        for i in range(w * 4):
            a, b, c = row[i - 4] if i > 3 else 0, up[i], up[i - 4] if i > 3 else 0
            near = min((abs(b - c), 0, a), (abs(a - c), 1, b), (abs(a + b - 2 * c), 2, c))[2]
            row[i] = (row[i] + (0, a, b, (a + b) // 2, near)[kind]) % 256
        out.append([tuple(row[i:i + 4]) for i in range(0, w * 4, 4)]); up = row
    return out


class Sizes(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(); self.addCleanup(folder.cleanup); self.file = Path(folder.name) / 'a.png'; self.to = Path(folder.name) / 'b.png'

    def of(self, data): self.file.write_bytes(data); return self.file

    def test_who_needs_more(self):
        self.assertEqual(missing(self.of(png(1040, 722))), (0, 2))
        self.assertEqual(missing(self.of(png(721, 975))), (3, 1))
        for fine in (png(1424, 1592), png(864, 42), png(1040, 722, colours=3), png(1040, 722, laced=1), b'\xff\xd8\xff\xe0' + bytes(40), b''): self.assertIsNone(missing(self.of(fine)))

    def test_its_own_dots_stay(self):
        w, h = 301, 302
        rows = b''.join(bytes([r % 5]) + bytes((r * 7 + i * i * 3 + i) % 256 for i in range(w * 4)) for r in range(h))
        before = dots(self.of(png(w, h, rows)).read_bytes()); add_dots(self.file, self.to); after = dots(self.to.read_bytes())
        self.assertEqual((len(after[0]), len(after)), (304, 304))
        self.assertEqual([row[3:] for row in after[2:]], before)
        self.assertEqual(set(after[0] + after[1]) | {dot for row in after for dot in row[:3]}, {(0, 0, 0, 0)})
        self.assertIsNone(missing(self.to))


    def test_partial_import_keeps_other_sizes(self):
        table = str(self.file)
        save_sizes(table, {'boost': (816, 254), 'old': (401, 403)})
        save_sizes(table, {'other': (301, 302), 'old': None})
        self.assertEqual(self.file.read_text(), 'boost,816,254\nother,301,302\n')
        save_sizes(table, {'other': (301, 302)})
        self.assertFalse(Path(table + '.new').exists())


if __name__ == '__main__': unittest.main()
