# The car drives beside the lane it has just laid, and three surfers with a ball for a head bowl down it into the crowd. Same road, light and crowd as the super weapons. Run by shot.py
SL = ROOT_ + '/strike.blend'; EP = ROOT_ + '/work/evolved-parts.blend'; stretch(3, int(os.getenv('I0', '450')), back=9.6, side=4.0, up=5.4, look=(12, -.4, 2.3)); q = random.Random(4); HERO = []; HOLES = []; W_ = .92
way = lambda m: -7.6 + 3.6 * sin((m - 2) / 13)      # sideways place of the lane, m metres ahead of the car
M0, M1 = -13, 21; ms = [M0 + 2 * i for i in range((M1 - M0) // 2 + 1)]; PT = [road(m, way(m))[0] for m in ms]
def joint(i):
    # where two tiles meet: the middle of the lane, sideways and up, tilted with the ground and raised until no bump sticks out
    a, b_ = PT[max(0, i - 1)], PT[min(len(PT) - 1, i + 1)]; d = V((b_.x - a.x, b_.y - a.y, 0)).normalized(); n = V((d.y, -d.x, 0)); S_ = (-3.9, -2.6, -1.3, 0, 1.3, 2.6, 3.9); h = [height(*(PT[i] + n * s).xy) for s in S_]
    z0 = sum(h) / len(h); k = sum(s * v for s, v in zip(S_, h)) / sum(s * s for s in S_); return z0 + max(0, max(v - z0 - k * s for s, v in zip(S_, h)) - .06), k, d, n
J = [joint(i) for i in range(len(PT))]
def smooth(k, i): r = range(max(0, i - 2), min(len(J), i + 3)); return sum(J[x][k] for x in r) / len(r)
FR = [(V((p.x, p.y, max(smooth(0, i), J[i][0]))), (J[i][3] + Z * smooth(1, i)).normalized()) for i, p in enumerate(PT)]
def bent(piece, i):
    # what a spline mesh does in Unreal: both ends of the tile follow the road, so neighbours share their edge
    me = still(SL, piece, 'Lane_Land', 17).copy(); (a, xa), (b_, xb) = FR[i], FR[i + 1]
    for v in me.vertices: t = (1 - v.co.y) / 2; v.co = (a + xa * -v.co.x * W_ + Z * v.co.z).lerp(b_ + xb * -v.co.x * W_ + Z * v.co.z, t)
    me.update(); return me
for i in range(len(PT) - 1):
    far = ((PT[i] + PT[i + 1]) / 2 - CAM).length > 30; n_ = 'Lane_Arrows' if i % 3 == 1 else 'Lane_Mesh'; place(bent(n_.replace('_Mesh', '') + '_LOD1' if far else n_, i), Matrix()); HOLES.append((ms[i] + 1, way(ms[i] + 1), 4.5))
def frame_at(m):
    i = max(0, min(len(FR) - 2, int((m - M0) // 2))); t = (m - M0) / 2 - i; a, b_ = FR[i], FR[i + 1]; c = a[0].lerp(b_[0], t); y = (a[0] - b_[0]).normalized(); x = -a[1].lerp(b_[1], t); x = (x - y * x.dot(y)).normalized(); return Matrix.Translation(c) @ Matrix((x, y, x.cross(y))).transposed().to_4x4()
place(still(SL, 'Lane_End_Mesh', 'Lane_End_Land', 17), frame_at(M1) @ Matrix.Scale(W_, 4, (1, 0, 0)))
gone = [o for k in D.collections if k.name.startswith('05 |') for o in k.objects if min((o.location.xy - p.xy).length for p in PT) < 4.8]; D.batch_remove(gone)     # no flowers through the boards
RZ = lambda a: Matrix.Rotation(radians(a), 4, 'Z'); TL = lambda *p: Matrix.Translation(p)
def kid(M, clip, f): l_ = deal(M.translation, _kq); place(look(l_, clip, f, 0 if (M.translation - CAM).length < 26 else 1, False), M)
def bowler(M, f, spin): kid(M, 'Surfer_Bowl', f); place(still(SL, 'StrikeBall_Mesh', 'Ball_Roll', spin), M @ TL(0, -.98, .42)); HERO.append((M.translation + Z * .5, 1.2))
bowler(frame_at(4.5) @ TL(1.0, 0, .12) @ RZ(24), 3, 1); bowler(frame_at(9.5) @ TL(-1.3, 0, .12) @ RZ(-10), 7, 1); bowler(frame_at(15) @ TL(.4, 0, .12), 10, 1)
# where the first one has hit the crowd
hit = frame_at(M1 + 1.5); bowler(hit @ RZ(70), 5, 1); c_ = hit.translation
for i, (x, y, z, a, b_, f) in enumerate(((-2.6, -1.0, 2.0, 40, 70, 2), (2.3, -.6, 2.6, -70, -60, 5), (-1.0, -2.0, 3.3, 200, 100, 8), (1.2, -2.6, 1.5, 120, -80, 11), (-3.8, -2.0, 3.0, 300, -60, 4), (3.9, -1.6, 1.4, 20, 85, 9))): M = hit @ TL(x, y, z) @ RZ(a) @ Matrix.Rotation(radians(b_), 4, 'Y'); kid(M, 'Surfer_PinFly', f); HERO.append((M.translation, 1.0))
for i, (x, y, f) in enumerate(((-3.6, 1.0, 4), (3.6, 1.4, 12), (5.1, -.6, 18), (-5.2, -.5, 9), (4.6, 3.4, 2))): p = (hit @ V((x, y, 0))).copy(); p.z = height(p.x, p.y); kid(facing(p, CAM, yaw=q.uniform(-30, 30)), 'Surfer_PinWobble', f)
s_ = c_ + Z * float(os.getenv('SZ', '5.4')); place(still(SL, 'StrikeSign_Mesh', 'Strike_Pop', 24), facing(s_, CAM) @ Matrix.Scale(float(os.getenv('SK', '1.25')), 4)); HOLES.append((M1 + 2, way(M1 + 2), 5.5))
for n, c in (('Coffin_Base', None), ('Count_Mesh', 'Count_Idle'), ('Bottle_5', None), ('CountBall_Mesh', 'Count_Idle')): place(still(EP, n, c, 5), CM @ TL(0, .30, 2.18) @ RZ(180))
crowd(int(os.getenv('KIDS', '170')), HOLES, HERO, near=8, far=66)
views('strike')
