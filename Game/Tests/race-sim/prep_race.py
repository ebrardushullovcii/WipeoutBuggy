import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
WORLDS = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(REPO, 'work', 'race-sim')
TRACKS = sys.argv[2:] or ['SaltRush', 'PipeDream']


def cm(p):
    return f'{p[0]*100:.2f} {-p[1]*100:.2f} {p[2]*100:.2f}'


def heading_dir(M):
    # build_content.py heading(): forward is M's Y axis in Blender -> Unreal (x, -y, z)
    return (M[0][1], -M[1][1], M[2][1])


for name in TRACKS:
    d = json.load(open(os.path.join(WORLDS, f'{name}.json'), encoding='utf8'))
    r = d['route']
    marks = d['markers']
    out = []
    out.append(f'name {name}')
    out.append(f'water {d["water"]*100:.2f}')
    out.append(f'step {r["step"]} {r["first"]} {r["length"]}')
    for p, h, b, sh in zip(r['points'], r['half'], r['bank'], r['shoulder']):
        out.append(f'pt {cm(p)} {h:.4f} {b:.6f} {sh:.4f}')
    for j in r['jumps']:
        out.append(f'jump {j["lip"]:.4f} {j["gap"]:.4f}')
    for br in r['bridges']:
        out.append(f'bridge {br:.4f}')
    for c in r['cuts']:
        out.append(f'cut {c["start"]:.4f} {c["end"]:.4f} {c["length"]:.4f}')
        for p, h in zip(c['points'], c['half']):
            out.append(f'cpt {cm(p)} {h:.4f}')
    for k, m in sorted(marks.items()):
        if k.startswith('Grid'):
            M = m['matrix']
            at = [M[i][3] for i in range(3)]
            hd = heading_dir(M)
            out.append(f'grid {cm(at)} {hd[0]:.5f} {hd[1]:.5f} {hd[2]:.5f}')
        elif k.startswith('Item'):
            M = m['matrix']
            at = [M[i][3] for i in range(3)]
            out.append(f'box {cm(at)}')
    for p in d['pieces']:
        role = 1 if p['role'] == 'ground' else 2 if p['role'] == 'trunk' else 0
        pname = re.sub(r'\s+', '_', p['name'])
        out.append(f'piece {role} {pname}')
    open(os.path.join(WORLDS, f'{name}.race.txt'), 'w', encoding='utf8').write('\n'.join(out) + '\n')
    grids = sum(1 for k in marks if k.startswith('Grid'))
    boxes = sum(1 for k in marks if k.startswith('Item'))
    print(f'{name}: len={r["length"]:.1f} pts={len(r["points"])} cuts={len(r["cuts"])} jumps={len(r["jumps"])} bridges={len(r["bridges"])} grids={grids} boxes={boxes} pieces={len(d["pieces"])} water={d["water"]}')
