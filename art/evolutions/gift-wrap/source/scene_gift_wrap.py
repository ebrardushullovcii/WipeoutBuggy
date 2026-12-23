# One parcel on its way back to the car, and a second group that has no idea yet. Run by stage.py
PIECE = HOME + '/gift-wrap.blend'; OLD = AR + '/more-weapons/harpoon-chain.blend'; FRAME = int(os.getenv('F', '4'))
stretch(3, 450, back=float(os.getenv('BACK', '9.0')), side=.6, up=4.6, look=(7, .2, 1.5))
kennel = CM @ Matrix.Translation((0, 1.60, 1.505)) @ Matrix.Rotation(pi, 4, 'Z')
L5 = 1.0
def flat_to(p, q, up=0.):
    """Stands at p with -Y towards q."""
    d = V(q) - V(p); return Matrix.Translation(V(p) + Z * up) @ Matrix.Rotation(math.atan2(d.y, d.x) + pi / 2, 4, 'Z')
def chain(a, b, sag=.0):
    n = max(1, round((b - a).length)); k = (b - a).length / n
    pts = [a.lerp(b, i / n) - Z * sag * 4 * (i / n) * (1 - i / n) for i in range(n + 1)]
    for p, q in zip(pts, pts[1:]):
        e = (q - p).normalized(); x = e.cross(Z).normalized() if abs(e.z) < .99 else X.copy()
        place(still(OLD, 'Chain_Meter'), Matrix.Translation(p) @ Matrix((x, e, x.cross(e))).transposed().to_4x4() @ Matrix.Diagonal((1.6, (q - p).length, 1.6, 1)))
def parcel(p, home, frame):
    """Six surfers in the seats, one of each look, and the parcel round them. +Y points at the car."""
    M = flat_to(p, home) @ Matrix.Rotation(pi, 4, 'Z')
    place(still(PIECE, 'GiftBundle_Mesh', 'Bundle_Drag', frame), M)
    for k in range(6):
        B_, h = bone_at(PIECE, 'GiftBundle_Rig', 'Bundle_Drag', frame, 'seat_%d' % (k + 1))
        place(look(LOOKS[k], 'Surfer_Wrapped', 1 + 4 * k, 0, False), M @ B_ @ Matrix.Translation(h) @ Matrix.Rotation(tau * k / 6, 4, 'Z'))
    return M
for o in ('Kennel_Base', 'Kennel_House', 'Kennel_WinchPlate', 'Kennel_Winch'):
    if o in lib(OLD): place(still(OLD, o), kennel)
turn = kennel @ Matrix.Translation((0, 0, .075)); os.getenv('L5') or place(still(PIECE, 'Kennel_Bow_Mesh'), turn)
HOLES = []
if os.getenv('L5'):                 # the finished weapon at level 5, from the same place: four dogs, one surfer each
    for i, (m, s_, f) in enumerate(((6.4, -3.5, 4), (7.5, .2, 9), (6.6, 3.4, 14), (13, -2.6, 0))):
        p, _ = road(m, s_); home = CM @ V((0, -2.0, .9)); d = home - p; d.z = 0; d.normalize(); q = p + d * 2.1 * 1.15
        D_ = flat_to(V((q.x, q.y, on(q.x, q.y).z)), p, .50) @ Matrix.Scale(1.15, 4)
        place(still(OLD, 'Dog_Mesh', 'Dog_Hold' if f else 'Dog_Fly', max(1, f)), D_); chain(D_ @ V((0, 0, .36)), kennel @ V((-.33, -.10, .20)), .2); HOLES.append((m, s_, 1.6)); HOLES.append((m - 2, s_ * .75, 1.4))
        kid(flat_to(p, home) @ Matrix.Rotation(pi, 4, 'Z'), 'Surfer_Dragged' if f else 'Run', 1 + 5 * i)
elif not os.getenv('EMPTY'):
    p, _ = road(6.4, -3.5); home = CM @ V((0, -2.3, .9)); M = parcel(p, home, FRAME)
    # the dog has the end of the chain in his teeth and pulls
    d = (home - p); d.z = 0; d.normalize(); q = p + d * 3.35; D_ = flat_to(V((q.x, q.y, on(q.x, q.y).z)), p, .50) @ Matrix.Scale(1.15, 4)
    for m in ('WrapDog_Mesh', 'WrapDog_Bow'): place(still(PIECE, m, 'Dog_Tug', 3), D_)
    chain(D_ @ V((0, .72, .30)), kennel @ V((-.33, -.10, .20)), .25)
    HOLES += [(6.4, -3.5, 2.8), (3.5, -2.4, 2.4)]
    # the next group: he is on his second lap
    c, _ = road(9.5, 4.2); R = 2.5
    for k in range(7):
        t = tau * k / 7 + .3; r = 1.05 if k else 0; g = on(c.x + r * math.cos(t), c.y + r * math.sin(t)); kid(facing(g, c + V((math.cos(t), math.sin(t), 0)) * 9 if k else CAM), 'Surfer_Huddled', 1 + 3 * k)
    ring = [on(c.x + 1.75 * math.cos(a), c.y + 1.75 * math.sin(a), .75 + .06 * a) for a in (tau * i / 13 for i in range(20))]
    for a, b in zip(ring, ring[1:]): chain(a, b)
    a = tau * 20 / 13; q = on(c.x + 2.2 * math.cos(a + .55), c.y + 2.2 * math.sin(a + .55), .62); e = V((-math.sin(a + .55), math.cos(a + .55), 0)); G_ = flat_to(q, q + e)
    for m in ('WrapDog_Mesh', 'WrapDog_Bow'): place(still(PIECE, m, 'Dog_Lap', 7), G_ @ Matrix.Scale(1.15, 4))
    HOLES += [(9.5, 4.2, 3.6)]
crowd(int(os.getenv('CROWD', '120')), HOLES, [], near=11, far=60)
if os.getenv('NEAR'):
    f = (M.translation - CAM); f.z = 0; f.normalize(); shots([('parcel', M.translation - f * 5.2 + Z * 2.6, M.translation + Z * 1.3, 32, -.35), ('laps', c - f * 6.5 + Z * 3.2, c + Z * .8, 32, -.35)]); raise SystemExit
shots([(scene + ('-level-5' if os.getenv('L5') else ''), CAM, TGT, float(os.getenv('LENS', '26')), -.35)])
