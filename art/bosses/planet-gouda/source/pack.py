"""Packs UV patches by their real outline. Blender's own packer lays more than a thousand patches into columns and wastes three quarters of the picture."""
import bmesh, numpy as np
from PIL import Image, ImageDraw
G = 512


def patches(obs):
    out = []
    for o in obs:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); L = bm.loops.layers.uv[0]; seen = set()
        for f in bm.faces:
            if f.index in seen: continue
            S = [f]; seen.add(f.index); part = []
            while S:
                g = S.pop(); part.append(g)
                for l in g.loops:
                    for m in l.link_loops:
                        if m.face.index not in seen and (l[L].uv - m.link_loop_next[L].uv).length < 1e-4 and (l.link_loop_next[L].uv - m[L].uv).length < 1e-4: seen.add(m.face.index); S.append(m.face)
            idx = []; uv = []; cut = []
            for g in part: idx += [l.index for l in g.loops]; uv += [tuple(l[L].uv) for l in g.loops]; cut.append(len(g.loops))
            out.append([o, np.array(idx), np.array(uv, float), np.cumsum(cut)[:-1]])
        bm.free()
    return out


def upright(uv):
    best = None
    for a in np.radians(np.arange(0, 90, 5)):
        c, s = np.cos(a), np.sin(a); q = uv @ np.array(((c, -s), (s, c))); lo = q.min(0); d = q.max(0) - lo
        if best is None or d[0] * d[1] < best[0]: best = (d[0] * d[1], q - lo, d)
    return (best[1], best[2]) if best[2][0] >= best[2][1] else (best[1][:, ::-1], best[2][::-1])


def pack(obs, gap=1.3, rounds=3, log=print):
    P = patches(obs)
    for p in P: p[2], d = upright(p[2]); p.append(d)
    P.sort(key=lambda p: -max(p[4])); area = 0
    for p in P:
        for q in np.split(p[2], p[3]): area += abs(np.dot(q[:, 0], np.roll(q[:, 1], 1)) - np.dot(q[:, 1], np.roll(q[:, 0], 1))) / 2
    k = (.56 / max(area, 1e-9)) ** .5; H = 2 * G; best = None
    for turn in range(rounds):
        occ = np.zeros((H, G), np.float32); place = []; top = 0; Fo = None; ok = True
        for p in P:
            m = None; found = None
            for flip in (0, 1):
                uv = p[2][:, ::-1] if flip else p[2]; q = uv * k * G; w, h = (q.max(0) + 2 * gap).astype(int) + 1
                if w >= G or h >= H: continue
                if max(w, h) <= 9: mask = np.ones((h, w), np.float32)
                else:
                    im = Image.new('L', (int(w), int(h))); d = ImageDraw.Draw(im)
                    for r in np.split(q + gap, p[3]): d.polygon([tuple(t) for t in r], fill=1, outline=1)
                    mask = np.array(im, np.float32); e = np.pad(mask, 1); mask = np.maximum.reduce([e[1:-1, 1:-1], e[:-2, 1:-1], e[2:, 1:-1], e[1:-1, :-2], e[1:-1, 2:], e[:-2, :-2], e[2:, 2:], e[:-2, 2:], e[2:, :-2]])
                lim = min(H, top + h + 2)
                if max(w, h) <= 9:
                    s = np.pad(occ[:lim].cumsum(0).cumsum(1), ((1, 0), (1, 0))); hit = s[h:, w:] - s[:-h, w:] - s[h:, :-w] + s[:-h, :-w]
                else:
                    if Fo is None: Fo = np.fft.rfft2(occ)
                    hit = np.fft.irfft2(Fo * np.conj(np.fft.rfft2(mask, (H, G))), (H, G))[:lim - h + 1, :G - w + 1]
                free = np.flatnonzero(hit.ravel() < .5)
                if len(free):
                    y, x = divmod(int(free[0]), hit.shape[1]); score = y + h
                    if found is None or score < found[0]: found = (score, x, y, flip, mask)
            if found is None: ok = False; break
            _, x, y, flip, mask = found; occ[y:y + mask.shape[0], x:x + mask.shape[1]] = np.maximum(occ[y:y + mask.shape[0], x:x + mask.shape[1]], mask); Fo = None if mask.size > 81 or 1 else Fo; top = max(top, y + mask.shape[0]); place.append((x, y, flip))
        log('PACK', turn, 'patches', len(P), 'height', top, 'of', G, 'filled %.0f%%' % (100 * area * k * k), flush=True)
        if ok and top <= G and (best is None or k > best[0]): best = (k, place)
        k *= (G / top) ** .5 * (.99 if ok else .8)
        if best and k <= best[0] * 1.01: break
    k, place = best; data = {o: np.empty(len(o.data.loops) * 2, np.float32) for o in obs}
    for p, (x, y, flip) in zip(P, place): uv = p[2][:, ::-1] if flip else p[2]; uv = (uv * k * G + gap + (x, y)) / G; data[p[0]][p[1] * 2] = uv[:, 0]; data[p[0]][p[1] * 2 + 1] = uv[:, 1]
    for o, a in data.items(): o.data.uv_layers[0].data.foreach_set('uv', a)
    return area * k * k
