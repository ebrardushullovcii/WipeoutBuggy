"""Real instruments for the band: plays recordings out of an SF2 file, one note at a time, so that every note can breathe.

The recordings are MuseScore_General, which its makers give away under the MIT licence (parts of it are public domain), so a game that's
sold may use them as long as it names them. docs/music-rights.md has the details and the text for the credits.
The file isn't in Git: `python recorded.py` fetches it (330 MB) from Debian's server and checks its sum."""
import functools, hashlib, os, struct, sys, tarfile, tempfile, urllib.request
import numpy as np
from numba import njit
from core import SR, ROOT, secs, svf, rng

URL = "http://deb.debian.org/debian/pool/main/m/musescore-general-soundfont/musescore-general-soundfont-lossless_0.2.1-1_all.deb"
SUM = "59287cbb0f424ec76d1bc269eee40dfe0b02252588d72eb016b5d2382e710a8f"
PATH = os.environ.get("BAND_SF2") or os.path.join(ROOT, "work", "MuseScore_General_Full.sf2")


def fetch():
    """Needs nothing but Python. A .deb is an old ar archive, and the recordings lie in the tar file inside."""
    if os.path.exists(PATH): return print("already there:", PATH)
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    with tempfile.TemporaryDirectory(dir=os.path.dirname(PATH)) as d:
        deb, new = os.path.join(d, "band.deb"), os.path.join(d, "band.sf2")
        urllib.request.urlretrieve(URL, deb)
        with open(deb, "rb") as f:
            f.seek(8)
            while True:
                head = f.read(60)
                if len(head) < 60: sys.exit("The package has no recordings in it.")
                name, size = head[:16].decode().strip(" /"), int(head[48:58])
                if name.startswith("data.tar"): break
                f.seek(size + size % 2, 1)
            s = hashlib.sha256()
            with tarfile.open(fileobj=f, mode="r|" + name.rpartition(".")[2]) as t:
                for m in t:
                    if m.isfile() and m.name.endswith(".sf2"):
                        with t.extractfile(m) as i, open(new, "wb") as o:
                            while part := i.read(1 << 20): s.update(part); o.write(part)
                        break
        if s.hexdigest() != SUM: sys.exit(f"That's another file than the one these songs were made with: {s.hexdigest()}")
        os.replace(new, PATH)
    print("ok", PATH)


# ---------------------------------------------------------------- reading the file

START = {8: 13500, 21: -12000, 23: -12000, 25: -12000, 26: -12000, 27: -12000, 28: -12000, 30: -12000, 33: -12000, 34: -12000, 35: -12000, 36: -12000, 38: -12000, 58: -1, 56: 100}
NOT_ADDED = {0, 1, 2, 3, 4, 12, 45, 50, 43, 44, 46, 47, 53, 54, 57, 58}   # only an instrument may set these, a preset can't add to them


def _chunks(d, o, e):
    while o < e:
        n = struct.unpack_from("<I", d, o + 4)[0]
        yield bytes(d[o:o + 4]), o + 8, n
        o += 8 + n + (n & 1)


@functools.lru_cache(1)
def bank():
    if not os.path.exists(PATH): sys.exit("The recorded instruments are missing. Run: python recorded.py")
    d = np.memmap(PATH, np.uint8, "r")
    t = {}
    for i, o, n in _chunks(d, 12, len(d)):
        kind = bytes(d[o:o + 4])
        for j, p, m in _chunks(d, o + 4, o + n):
            if kind == b"sdta" and j == b"smpl": t["pcm"] = np.frombuffer(d, "<i2", m // 2, p)
            if kind == b"pdta": t[j.decode()] = bytes(d[p:p + m])
    def rows(k, f): return list(struct.iter_unpack(f, t[k]))
    def zones(heads, bags, gens, mods, last):
        out = []
        for a, b in zip(heads, heads[1:]):
            common, cm, zs = {}, [], []
            for k in range(a, b):
                g = {o: v for o, v in gens[bags[k][0]:bags[k + 1][0]]}
                m = mods[bags[k][1]:bags[k + 1][1]]
                if last in g: zs.append(({**common, **g}, cm + m))
                elif k == a: common, cm = g, m
            out.append(zs)
        return out
    gen, mod = "<Hh", "<HHhHH"
    ph, ih = rows("phdr", "<20sHHHIII"), rows("inst", "<20sH")
    return dict(pcm=t["pcm"], samples=rows("shdr", "<20sIIIIIBbHH"),
                presets={(h[2], h[1]): z for h, z in zip(ph, zones([h[3] for h in ph], rows("pbag", "<HH"), rows("pgen", gen), rows("pmod", mod), 41))},
                inst=zones([h[1] for h in ih], rows("ibag", "<HH"), rows("igen", gen), rows("imod", mod), 53))


def _in(g, k, x):
    r = g.get(k)
    return r is None or (r & 255) <= x <= ((r >> 8) & 255)


def _push(mods, g, vel):
    """What a harder stroke changes. Only strength as a source, the rest needs a keyboard."""
    for src, dest, amount, by, _ in mods:
        if src & 255 == 2 and by == 0 and dest in (8, 9, 11, 26, 34, 48, 51, 52):
            x = vel / 127
            if src & 256: x = 1 - x
            kind = src >> 10
            if kind == 1: x = min(1, -20 / 96 * np.log10(max(1 - x, 1e-5) ** 2))
            if kind == 2: x = 1 - min(1, -20 / 96 * np.log10(max(x, 1e-5) ** 2))
            if kind == 3: x = float(x >= .5)
            if src & 512: x = 2 * x - 1
            g[dest] = g.get(dest, START.get(dest, 0)) + amount * x


@functools.lru_cache(None)
def regions(where, key, vel):
    b, out = bank(), []
    for pg, pm in b["presets"][where]:
        if not (_in(pg, 43, key) and _in(pg, 44, vel)): continue
        for ig, im in b["inst"][pg[41]]:
            if not (_in(ig, 43, key) and _in(ig, 44, vel)): continue
            g = {**START, **ig}
            for k, v in pg.items():
                if k not in NOT_ADDED and k != 41: g[k] = g.get(k, 0) + v
            _push(im + pm, g, vel)
            out.append(g)
    return out


# ---------------------------------------------------------------- playing

@njit(cache=True)
def _read(pcm, out, step, start, end, la, lb, loop, off):
    p = start + off
    for n in range(len(out)):
        i = int(p)
        if loop == 0 and i >= end - 2: return n
        f = p - i
        a, b, c, d = pcm[max(i - 1, start)], pcm[i], pcm[i + 1], pcm[i + 2]
        out[n] = (b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))) / 32768.0
        p += step[n]
        if loop and p >= lb: p -= lb - la
    return len(out)


def _t(c): return 2.0 ** (c / 1200)


def _env(g, k, n, off, key, dbs):
    """Delay, attack, hold, decay, sustain, release. k is the number of the first of them, dbs: a curve in dB, not straight."""
    t = np.arange(n) / SR
    de, at, ho, dc = _t(g.get(k, -12000)), _t(g.get(k + 1, -12000)), _t(g.get(k + 2, -12000) + g.get(k + 6, 0) * (60 - key)), _t(g.get(k + 3, -12000) + g.get(k + 7, 0) * (60 - key))
    su, re = g.get(k + 4, 0), _t(g.get(k + 5, -12000))
    if not dbs:
        s = 1 - min(1000, max(0, su)) / 1000
        e = np.where(t < de + at, np.clip((t - de) / at, 0, 1), np.maximum(s, 1 - np.maximum(t - de - at - ho, 0) / dc))
        if off < n: e[off:] = np.maximum(0, e[off] - (t[off:] - t[off]) / re)
        return e
    down = np.minimum(np.maximum(t - de - at - ho, 0) / dc * 100, min(1440, max(0, su)) / 10)
    e = np.clip((t - de) / at, 0, 1) * 10 ** (-down / 20)
    if off < n: e[off:] *= 10 ** (-np.minimum((t[off:] - t[off]) / max(re, .012) * 100, 200) / 20)
    return e


def note(where, n, d, v=.8, i=0, cents=None, bright=0, let=None):
    """One recorded note, stereo. where: (bank, program), a drum kit has bank 128. d: seconds until it's let go. cents: a curve of pitch.
    bright: cents to open the filter. let: how long it may ring after that."""
    key, vel = int(round(n)), int(np.clip(round(v * 127), 1, 127))
    out = None
    r = rng(f"{where}{key}{i % 4}")
    small = r.uniform(-3, 3)
    for g in regions(where, key, vel):
        b = bank()
        s = b["samples"][g[53]]
        root = g[58] if g[58] >= 0 else s[6]
        tune = (key - root) * g[56] + g.get(51, 0) * 100 + g.get(52, 0) + s[7] + small + (n - key) * 100
        a = s[1] + g.get(0, 0) + 32768 * g.get(4, 0)
        e = s[2] + g.get(1, 0) + 32768 * g.get(12, 0)
        la, lb = s[3] + g.get(2, 0) + 32768 * g.get(45, 0), s[4] + g.get(3, 0) + 32768 * g.get(50, 0)
        loop = g.get(54, 0) & 1
        tail = min(_t(g[38]) * .7, let if let is not None else 2.5)
        size = secs(d + max(tail, .03))
        one = s[5] * 2 ** (tune / 1200) / SR
        if not loop: size = min(size, int((e - a) / one * 1.06) + 10)
        t = np.arange(size) / SR
        c = np.zeros(size) if cents is None else np.interp(t, np.linspace(0, d, len(cents)), cents)
        off = min(secs(d), size)
        fc = g[8] + bright
        if g.get(7, 0) or g.get(11, 0):
            m = _env(g, 25, size, off, key, False)
            c = c + m * g.get(7, 0)
            fc = fc + m * g.get(11, 0)
        x = np.zeros(size)
        _read(b["pcm"], x, one * 2 ** (c / 1200), a, e, la, lb, loop, float(r.integers(0, 3)))
        if np.min(fc) < 13400 or g.get(9, 0) > 30:
            x = svf(x, np.minimum(8.176 * 2 ** (np.minimum(fc, 13500) / 1200), 19500), max(.5, .707 * 10 ** (g.get(9, 0) / 200)))[0]
        x *= _env(g, 33, size, off, key, True) * 10 ** (-max(0, g.get(48, 0)) * .4 / 200)
        p = (np.clip(g.get(17, 0) / 500, -1, 1) + 1) * np.pi / 4
        y = np.stack([x * np.cos(p), x * np.sin(p)], axis=1)
        if out is None: out = y
        else:
            if len(y) > len(out): out, y = y, out
            out[:len(y)] += y
    if out is None: raise KeyError((where, n, v))
    k = min(secs(.008), len(out))
    out[-k:] *= np.linspace(1, 0, k)[:, None]
    return out * (v ** 1.6) * 1.4


if __name__ == "__main__":
    fetch()
