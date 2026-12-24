"""Turns the animals of art/wildlife into plain meshes plus one small picture of all their movements, like bake_props.py does for the weapons.

  python bake_wildlife.py <folder with the GLB files> <output folder> [folder with the GLB files of export_wildlife.py]

Two things are different here: the animals have no pictures, only paint in their points, and every animal has four meshes, from close up to far away.
In wildlife.exr every row is one frame and every bone takes three pixels. wildlife.json says where each clip starts.
"""
import json, os, shutil, struct, sys
import numpy as np
from bake_props import FPS, P3, Clip, Glb, exr

# File, then the pieces in it. The gopher runs in the ball's skeleton, so both play the same clips.
PIECES = {'Vulture': ['Vulture'], 'Heron': ['Heron'], 'Beaver': ['Beaver'], 'Tumbleweed': ['Tumbleweed', 'Gopher']}
# What the small surprises add, on the same skeletons: more pieces, and more clips for them. The beaver plays his new ones himself, but the plain ball never bursts.
MORE = {'Tumbleweed': ('tumbleweed-derby', ['GoldenTumbleweed', 'ChestInside', *(f'StartNumber_{i:02}' for i in range(1, 13))], []), 'Beaver': ('beaver-inspector', ['Checklist', 'Whistle'], ['Beaver'])}
LOOPS = {'SitIdle', 'Fly', 'FlyGlide', 'StandIdle', 'ReedIdle', 'GnawIdle', 'RunLoop', 'Swim', 'Rest', 'DashLoop', 'RollLoop', 'Beaver_Point'}
LEVELS = 4


def mesh(g, name, joints):
    """Points, paint, triangles and the three strongest bones of each point. Bones count in the order of joints."""
    node = g.nodes[g.by[name]]; skin = g.j['skins'][node['skin']]; order = np.array([joints.index(j) for j in skin['joints']])
    at, tris, n = {}, [], 0
    for p in g.j['meshes'][node['mesh']]['primitives']:
        a = p['attributes']; v = g.get(a['POSITION']).astype(float); paint = g.get(a['COLOR_0']).astype(float)
        if paint.shape[1] == 3: paint = np.column_stack([paint, np.zeros(len(paint))])
        j, w = g.get(a['JOINTS_0']).astype(int), g.get(a['WEIGHTS_0']).astype(float)
        k = np.argsort(-w, 1)[:, :3]; j, w = np.take_along_axis(j, k, 1), np.take_along_axis(w, k, 1); w /= np.maximum(w.sum(1, keepdims=True), 1e-9)
        j = order[np.where(w > 1e-4, j, j[:, :1])]
        for key, val in dict(POSITION=v, NORMAL=g.get(a['NORMAL']), COLOR_0=paint, TEXCOORD_0=np.zeros((len(v), 2)), TEXCOORD_1=j[:, :2], TEXCOORD_2=w[:, :2], TEXCOORD_3=np.stack([j[:, 2], w[:, 2]], 1)).items():
            at.setdefault(key, []).append(np.asarray(val, np.float32))
        tris.append(g.get(p['indices']).reshape(-1, 3).astype(int) + n); n += len(v)
    return {k: np.concatenate(v) for k, v in at.items()}, np.concatenate(tris)


def save(path, at, tris):
    views, acc, data = [], [], b''
    def add(a, kind, target):
        nonlocal data
        raw = np.ascontiguousarray(a).tobytes(); views.append(dict(buffer=0, byteOffset=len(data), byteLength=len(raw), target=target)); data += raw
        e = dict(bufferView=len(views) - 1, componentType=5126 if a.dtype == np.float32 else 5125, count=a.size if kind == 'SCALAR' else len(a), type=kind)
        if kind == 'VEC3': e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        acc.append(e); return len(acc) - 1
    name = os.path.basename(path)[:-4]
    attributes = {k: add(v, f'VEC{v.shape[1]}', 34962) for k, v in at.items()}
    shape = dict(attributes=attributes, indices=add(tris.astype(np.uint32).ravel(), 'SCALAR', 34963), material=0)
    j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name)], materials=[dict(name='Wildlife')], meshes=[dict(name=name, primitives=[shape])], accessors=acc, bufferViews=views, buffers=[dict(byteLength=len(data))])
    t = json.dumps(j, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 28 + len(t) + len(data)) + struct.pack('<I4s', len(t), b'JSON') + t + struct.pack('<I4s', len(data), b'BIN\0') + data)


def moves(g, joints, bind, but=()):
    """Every bone in every frame of every clip, in Unreal's axes and still in metres."""
    rows, table = [], {}
    for a in sorted((a for a in g.j['animations'] if a['name'] not in but), key=lambda a: a['name']):
        c = Clip(g, a, None); n = c.span(set(joints))
        m = np.stack([c.place(k) @ b for k, b in zip(joints, bind)], 1)
        out = np.zeros((n, len(joints), 3, 4)); out[..., :3] = P3 @ m[..., :3, :3] @ P3; out[..., 3] = m[..., :3, 3] @ P3
        table[a['name']] = [sum(map(len, rows)), n, FPS, a['name'] in LOOPS]; rows.append(out)
    return np.concatenate(rows), table


def main(src, out, extra=None):
    if os.path.isdir(out): shutil.rmtree(out)
    os.makedirs(os.path.join(out, 'pieces'))
    pieces, sheets, start = {}, [], 0
    for file, names in PIECES.items():
        g = Glb(os.path.join(src, file + '.glb'))
        skin = g.j['skins'][g.nodes[g.by[names[0] + '_LOD0']]['skin']]; joints = skin['joints']
        bind = g.get(skin['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)
        sheet, clips = moves(g, joints, bind)
        old = dict(clips); add = os.path.join(extra or '', MORE[file][0] + '.glb') if file in MORE else ''; h = Glb(add) if extra and os.path.exists(add) else None
        if file in MORE and not h: print('missing', MORE[file][0])
        if h:
            names_ = [g.nodes[i]['name'] for i in joints]; theirs = h.j['skins'][h.nodes[h.by[MORE[file][1][0] + '_LOD0']]['skin']]['joints']; there = {h.nodes[i]['name']: i for i in theirs}
            if set(there) != set(names_): raise SystemExit(f'{add}: different skeleton {sorted(set(there) ^ set(names_))}')
            more, new = moves(h, [there[n] for n in names_], bind, old)
            clips.update({k: [c[0] + len(sheet), *c[1:]] for k, c in new.items()}); sheet = np.concatenate([sheet, more])
        lost = LOOPS & set(clips) ^ {n for n, c in clips.items() if c[3]}
        if lost: raise SystemExit(f'{file}: {lost}')
        for c in clips.values(): c[0] += start
        for name in [*names, *(MORE[file][1] if h else ())]:
            tris = []; own = name in names; f = g if own else h; mine = joints if own else [there[n] for n in names_]; can = clips if not own or not h or name in MORE[file][2] else {k: clips[k] for k in old}
            for level in range(LEVELS):
                at, t = mesh(f, f'{name}_LOD{level}', mine); save(os.path.join(out, 'pieces', f'Wild_{name}_{level}.glb'), at, t); tris.append(len(t))
            pieces[name] = dict(levels=LEVELS, clips=can)
            print(f'{name:11} {"/".join(map(str, tris))} triangles, {len(joints)} bones  {" ".join(f"{k}:{v[1]}{"~" if v[3] else ""}" for k, v in can.items())}')
        sheets.append(sheet); start += len(sheet)
    wide = max(s.shape[1] for s in sheets); all_ = np.zeros((start, wide * 3, 4)); y = 0
    for s in sheets: all_[y:y + len(s), :s.shape[1] * 3] = s.reshape(len(s), -1, 4); y += len(s)
    exr(os.path.join(out, 'wildlife.exr'), all_)
    json.dump(dict(pieces=pieces), open(os.path.join(out, 'wildlife.json'), 'w'), separators=(',', ':'))
    print('wildlife.exr', all_.shape[1], 'x', all_.shape[0], 'largest move', round(float(np.abs(all_[..., 3]).max()), 1), 'm')


if __name__ == '__main__': main(*sys.argv[1:4])
