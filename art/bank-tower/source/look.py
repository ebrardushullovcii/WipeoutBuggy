"""Quick looks. python look.py out.png "s,l s,l ..." [turn] [width] [samples] [middle height, view height, middle x] [Clip:seconds]"""
import sys
from stage import *
A = sys.argv[1:]; OUT, TIERS = A[0], [tuple(map(int, q.split(','))) if q[0].isdigit() else q for q in A[1].split()]            # or loose pieces: X_Sack X_Shark
TURN = float(A[2]) if len(A) > 2 else 0; W = int(A[3]) if len(A) > 3 else 900; SPP = int(A[4]) if len(A) > 4 else 8
CLOSE = [float(q) for q in A[5].split(',')] if len(A) > 5 and A[5] != '-' else None
bpy.ops.wm.read_factory_settings(use_empty=True); g = model(); sc = bpy.context.scene; cycles(sc, SPP); plain(sc)
CLIPS = A[6].split() if len(A) > 6 else []
if len(TIERS) == 1 and len(CLIPS) > 1: TIERS = TIERS * len(CLIPS)
GAP = 0 if len(TIERS) == 1 else 5 if isinstance(TIERS[0], str) else 19
for i, m in enumerate(TIERS):
    pose, show, hide = {}, (), ()
    if CLIPS: import moves; c, t = CLIPS[i % len(CLIPS)].split(':'); pose, show, hide = moves.pose(g, c, float(t), m)
    if isinstance(m, str): tower(g, 0, 0, ((i - (len(TIERS) - 1) / 2) * 5, 0, 0), TURN, pose, show, hide, names=[n for n in g['P'] if n.startswith(m)]); continue
    tower(g, *m, ((i - (len(TIERS) - 1) / 2) * GAP, 0, 0), TURN, pose, show, hide)
if CLOSE:
    z, h = CLOSE[:2]; x = CLOSE[2] if len(CLOSE) > 2 else 0; el = CLOSE[3] if len(CLOSE) > 3 else 4; d = 60; shoot(OUT, (x, -d * cos(radians(el)), z + d * sin(radians(el))), (x, 0, z), 36 * d / h, (W, W))
elif len(TIERS) > 1: w = len(TIERS) * GAP + 2; shoot(OUT, (0, -170, 12), (0, 0, 12.6), 36 * 170 / w, (W, int(W * 29 / w)))
elif isinstance(TIERS[0], str): shoot(OUT, (-6, -25, 5), (0, 0, 2.2), 36 * 25 / 5.4, (W, W))
else: h = 17 if max(TIERS[0]) < 3 else 28; shoot(OUT, (-14, -58, 9), (0, 0, h * .46), 36 * 60 / h, (W, W))
