"""The approved surfer's new mouth: the same grin, lower, with a lip line and clear skin under the nose. Same grin as mouth() in ../../../icons/source/cast.py.
The skin underneath is his own: the original painting script is replayed without the old mouth, so freckles and blush stay exactly where they were.
Reads the original pictures in ../../source/maps, never changes them, and writes the corrected ones to maps/. Needs Pillow and NumPy. python mouth.py"""
from PIL import Image
import numpy as np, os
from atlas import PAD
HERE = os.path.dirname(os.path.abspath(__file__)); OLD = os.path.join(HERE, '../../source/maps'); NEW = os.path.join(HERE, 'maps')


def clean_skin():
    """Replay ../../source/paint.py with the same random numbers, but without his mouth, in a scratch folder."""
    d = os.path.abspath(os.path.join(HERE, '../work/replay')); os.makedirs(d + '/maps', exist_ok=True); t = open(os.path.join(HERE, '../../source/paint.py'), encoding='utf8').read(); a = "os.chdir(os.path.dirname(os.path.abspath(__file__)))"; b = " if not b:\n  smile("; c = "  poly([(1020,696),(1028,663),(1037,696)],'#6f251c')\n"; assert a in t and b in t and c in t
    i = t.index(b); j = t.index(c); t = t[:i] + " if not b:\n" + t[j + len(c):]; t = t.replace(a, 'os.chdir(%r)' % d); home = os.getcwd(); exec(compile(t, 'replay', 'exec'), {'__name__': 'replay'}); os.chdir(home); return Image.open(d + '/maps/face0.png').convert('RGB')


def repaint(img, clean):
    O, C = [np.asarray(i.convert('RGB')).astype(np.float32) / 255 for i in (img, clean)]; diff = (O != C).any(2); ys, xs = np.nonzero(diff); print('old mouth sat at x %d-%d, y %d-%d, the rest replays identically' % (xs.min(), xs.max(), ys.min(), ys.max())); assert xs.min() > 780 and xs.max() < 1240 and ys.min() > 560 and ys.max() < 860
    out = C.copy(); h, w = C.shape[:2]; Y, X = np.mgrid[:h, :w].astype(np.float32); y0, y1, x0, x1 = 440, 960, 700, 1310; P = C[y0:y1, x0:x1].copy(); x, y = X[y0:y1, x0:x1], Y[y0:y1, x0:x1]
    # the grin
    u = (x - 1006) / 176; q = np.sqrt(np.clip(1 - u * u, 0, 1)); top = 742 - 44 * u * u - 10 * u; low = top + 118 * q ** 1.15; cov = lambda d: np.clip(d + .5, 0, 1)[..., None]; ins = abs(u) < 1; mix = lambda P, c, k: P * (1 - k) + np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32) * k
    d = np.where(ins, np.minimum(y - top, low - y), -9); P = mix(P, 'a8402a', cov(np.where(ins, np.minimum(y - top + 7 * q ** .5, low + 11 * q ** .5 - y), -9))); P = mix(P, '431424', cov(d))
    P = mix(P, 'ff6d72', cov(np.minimum(d - 6, 34 - np.hypot((x - 990) / 2.1, y - 864)))); P = mix(P, 'fff8e4', cov(np.minimum(np.minimum(d - 9, top + 9 + 30 * q - y), (.90 - abs(u)) * 176))); P = mix(P, '5a1c22', cov(np.minimum(np.minimum(d - 9, top + 10 + 30 * q - y), (y - top - 14) * .30 - abs(x - 1016))))
    out[y0:y1, x0:x1] = P; return Image.fromarray(np.uint8(np.clip(out * 255 + .5, 0, 255)))


def main():
    if os.path.exists(NEW + '/surfer-face.png') and np.array_equal(np.asarray(Image.open(OLD + '/face0.png').convert('RGB')), np.asarray(Image.open(NEW + '/surfer-face.png').convert('RGB'))): print('The originals already have the corrected mouth. The first versions are in the Git history.'); return
    old, base = Image.open(OLD + '/face0.png').convert('RGB'), Image.open(OLD + '/surfer-base.png').convert('RGB'); new = repaint(old, clean_skin()); new.save(NEW + '/surfer-face.png')
    # his game picture: only the pixels of the mouth area are replaced
    size = (1536 - 2 * PAD, 768 - 2 * PAD); a, b = [np.asarray(i.resize(size, Image.Resampling.LANCZOS)) for i in (old, new)]; B = np.asarray(base).copy(); R = B[PAD:PAD + size[1], PAD:PAD + size[0]]; print('original game picture matches its source face:', int(np.abs(R.astype(int) - a).max()))
    d = (a != b).any(2); R[d] = b[d]; Image.fromarray(B).save(NEW + '/surfer-base.png'); ys, xs = np.nonzero((np.asarray(old) != np.asarray(new)).any(2)); print('changed area on the face, of 2048 x 1024: x %d-%d, y %d-%d, %.1f%%' % (xs.min(), xs.max(), ys.min(), ys.max(), 100 * len(xs) / (2048 * 1024)))
    print('changed pixels in the game picture %.2f%%' % (100 * (np.asarray(base) != B).any(2).mean()))


if __name__ == '__main__': main()
