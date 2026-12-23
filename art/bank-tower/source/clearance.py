"""Do parts run through each other? python clearance.py mix|own|arms|shark"""
import sys
import numpy as np
from stage import *
from mathutils.bvhtree import BVHTree
import moves
from tiers import *
K = sys.argv[-1]; g = model(); P, WM = g['P'], g['WM']; VC = {n: np.array([v.co for v in o.data.vertices]) for n, o in P.items() if o.data}; PO = {n: [p.vertices[:] for p in o.data.polygons] for n, o in P.items() if o.data}
MIXES = [(s, l) for s in range(7) for l in range(7) if legal(s, l)]


def tree(n, M): M = np.array(M); return BVHTree.FromPolygons([V(p) for p in VC[n] @ M[:3, :3].T + M[:3, 3]], PO[n])


def worlds(pose, m):
    W = {}; up, k = place(*m)
    def w(n):
        if n not in W:
            o = P[n]; b = pose.get(n, o.matrix_basis)
            if n == 'CL_Head': b = Matrix.Translation(up) @ b @ Matrix.Scale(k, 4)
            W[n] = w(o.parent.name) @ b if o.parent else b
        return W[n]
    for n in P: w(n)
    return W


if K == 'mix':                                  # new parts of one path against new parts of the other
    seen = set(); T = {}
    for m in MIXES:
        W = worlds({}, m); v = [n for n in visible(*m) if n in PO]
        def at(n): k = (n, tuple(round(x, 3) for r in W[n] for x in r)); T[k] = T.get(k) or tree(n, W[n]); return k
        for a in v:
            for b in v:
                if a[0] == 'S' and b[0] == 'L':
                    k = at(a), at(b)
                    if k in seen: continue
                    seen.add(k); c = len(T[k[0]].overlap(T[k[1]]))
                    if c: print(f'TOUCH {a} and {b}: {c} faces, first at {m}')
    print('pairs checked', len(seen))
if K == 'own':                                  # her shell, hair and arms against the bank of each tier, open and laughing
    for m in ((0, 0), (3, 0), (6, 0), (0, 3), (2, 3), (0, 6), (2, 6)):
        v = [n for n in visible(*m) if n in PO]; mine = [n for n in v if n[:2] == 'CL' and n[3:] not in ('Ground', 'Steps', 'Bank', 'Columns', 'Beam') or n[:2] == 'S3']
        for clip, t in (('Idle', 0), ('Laugh', .2), ('Snap', .05), ('Closed', 0)):
            W = worlds(moves.pose(g, clip, t)[0], m)
            for b in v:
                if b in mine or b[0] != 'L' and b[:2] != 'S6': continue
                q = tree(b, W[b])
                for a in mine:
                    c = len(tree(a, W[a]).overlap(q))
                    if c: print(f'TOUCH {m} {clip}: {a} and {b}, {c} faces')
    print('own checked')
if K == 'arms':                                 # her arms, hat and pearls against what is around them, in every move
    MOVE = ['CL_Fore_L', 'CL_Fore_R', 'CL_Hand_L', 'CL_Hand_R', 'CL_Hat', 'S3_Hat'] + [f'S1_Glove_{k}' for k in (1, 2, 3, 4)]; STILL = ['CL_Beam', 'CL_Columns', 'CL_Curls', 'CL_Eye_L', 'CL_Eye_R', 'CL_Upper_L', 'CL_Upper_R', 'CL_Lid', 'CL_Shell', 'S2_Vault', 'S3_Shell', 'S3_Lid', 'S3_Cards', 'S4_Register', 'S5_Umbrella', 'S6_Fountain', 'L3_Beam', 'L3_Neon', 'L3_Columns', 'L6_Tower', 'L6_Reception']; res = {}
    for m in ((0, 0), (2, 0), (3, 0), (5, 2), (6, 0), (2, 3), (2, 6)):
        v = set(visible(*m))
        for clip, (f, T, loop, _) in moves.CLIPS.items():
            if not f: continue
            for q in range(0, round(T * 4) + 1):
                W = worlds(moves.pose(g, clip, q / 4)[0], m); C = {}
                for a in MOVE:
                    if a not in v: continue
                    for b in STILL:
                        if b not in v or (a.endswith('Hat') and b.endswith('Lid')): continue
                        for n in (a, b): C[n] = C.get(n) or tree(n, W[n])
                        c = len(C[a].overlap(C[b]))
                        if c > res.get((clip, a, b), (0,))[0]: res[clip, a, b] = c, q / 4, m
    for (c, a, b), (k, t, m) in sorted(res.items(), key=lambda x: -x[1][0]):
        if k > 14: print(f'CONTACT {c}: {a} in {b}, {k} faces at {t} s, mix {m}')
    print('moves checked')
if K == 'shark':                                # the shark against his window, desk and office
    for m, pre, L in (((0, 5), 'L3', ['L3_Bank', 'L3_Beam', 'L3_Columns']), ((0, 6), 'L6', ['L6_Tower', 'L6_Desk'])):
        for clip in ('Idle', 'Closed', 'KnockedOut', 'Shark_Bite'):
            T = moves.CLIPS[clip][1]; res = {}
            for q in range(0, round(T * 4) + 1):
                W = worlds(moves.pose(g, clip, q / 4)[0], m); S = {b: tree(b, W[b]) for b in L}
                for n in ('Body', 'Head', 'Jaw', 'Arm_L', 'Arm_R', 'Fore_L', 'Fore_R', 'Hand_L', 'Hand_R', 'Case', 'CaseFront'):
                    t = tree(f'{pre}_Shark_{n}', W[f'{pre}_Shark_{n}'])
                    for b in L:
                        c = len(t.overlap(S[b]))
                        if c > res.get((n, b), (0,))[0]: res[n, b] = c, q / 4
            for (n, b), (c, t) in res.items():
                if c > 8: print(f'CONTACT {clip}: {pre} {n} in {b}, {c} faces at {t} s')
    print('shark checked')
