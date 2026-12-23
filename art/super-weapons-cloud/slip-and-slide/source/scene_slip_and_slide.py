# The car drives beside the run it has just left behind, and the coffins overtake it. Same road, light and crowd as the other super weapons. Run by shot.py
SL = ROOT_ + '/slip-and-slide.blend'; SB = ROOT_ + '/surfer-bob.blend'; stretch(3, int(os.getenv('I0', '450')), back=11.4, side=3.0, up=6.9, look=(14, 1.2, 2.3)); q = random.Random(4); HERO = []; HOLES = []
way = lambda m: -7.0 + 6.2 * sin((m - 5) / 15)      # sideways place of the run, m metres ahead of the car

M0, M1 = -13, 43; ms = [M0 + 2 * i for i in range((M1 - M0) // 2 + 1)]; PT = [road(m, way(m))[0] for m in ms]
def joint(i):
    # where two tiles meet: middle of the ice, sideways and up, tilted with the ground and raised until no bump sticks out
    a, b_ = PT[max(0, i - 1)], PT[min(len(PT) - 1, i + 1)]; d = V((b_.x - a.x, b_.y - a.y, 0)).normalized(); n = V((d.y, -d.x, 0)); S_ = (-4.9, -3.4, -1.7, 0, 1.7, 3.4, 4.9); h = [height(*(PT[i] + n * s).xy) for s in S_]
    z0 = sum(h) / len(h); k = sum(s * v for s, v in zip(S_, h)) / sum(s * s for s in S_); up = max(v - z0 - k * s for s, v in zip(S_, h)); return z0 + max(0, up + .02), k, d, n
J = [joint(i) for i in range(len(PT))]
def smooth(k, i): r = range(max(0, i - 2), min(len(J), i + 3)); return sum(J[x][k] for x in r) / len(r)
FR = [(V((p.x, p.y, max(smooth(0, i), J[i][0]))), (J[i][3] + Z * smooth(1, i)).normalized(), Z) for i, p in enumerate(PT)]
def bent(piece, clip, i):
    # what a spline mesh does in Unreal: both ends of the tile follow the road, so neighbours share their edge
    me = still(SL, piece, clip, 22).copy(); (a, xa, za), (b_, xb, zb) = FR[i], FR[i + 1]
    for v in me.vertices: t = (1 - v.co.y) / 2; v.co = (a + xa * -v.co.x + za * v.co.z).lerp(b_ + xb * -v.co.x + zb * v.co.z, t)
    me.update(); return me
for i in range(len(PT) - 1):
    far = ((PT[i] + PT[i + 1]) / 2 - CAM).length; n_ = 'IceRun_Mesh' if i % 4 != 2 else 'IceRun_Frozen'; place(bent(n_ if far < 26 else n_.replace('_Mesh', '') + '_LOD1', 'IceRun_Freeze', i), Matrix()); HOLES.append((ms[i] + 1, way(ms[i] + 1), 5.3))
def frame_at(m):
    i = max(0, min(len(FR) - 2, int((m - M0) // 2))); t = (m - M0) / 2 - i; a, b_ = FR[i], FR[i + 1]; c = a[0].lerp(b_[0], t); y = (a[0] - b_[0]).normalized(); x = -a[1].lerp(b_[1], t); x = (x - y * x.dot(y)).normalized(); return Matrix.Translation(c) @ Matrix((x, y, x.cross(y))).transposed().to_4x4()
place(still(SL, 'IceRun_End_Mesh', 'IceRun_End_Freeze', 22), frame_at(M1))
gone = [o for k in D.collections if k.name.startswith('05 |') for o in k.objects if min((o.location.xy - p.xy).length for p in PT) < 5.6]; D.batch_remove(gone)     # no flowers through the ice
def on_ice(m, o=0): return frame_at(m) @ Matrix.Translation((o, 0, .17))
def rider(M, clip, f):
    l_ = deal(M.translation, _kq); far = (M.translation - CAM).length; place(look(l_, clip, f, 0 if far < 24 else 1, False), M); place(still(SB, 'Extra_Bib' if far < 30 else 'Extra_Bib_LOD1', clip, f), M)
def coffin(M, clip, f, k=1.25, lod=''):      # a quarter bigger, riders included
    M = M @ Matrix.Scale(k, 4); place(still(SL, 'CoffinBob_' + (lod or 'Mesh'), clip, f), M); HERO.append((M.translation + Z * 2.1, 2.5))
    for i in range(3):
        B_, h = bone_at(SL, 'CoffinBob_Rig', clip, f, 'seat_%d' % (i + 1)); rider(M @ B_ @ Matrix.Translation(h), ('Surfer_BobRide', 'Surfer_BobCling', 'Surfer_BobRide')[(i + f) % 3], 1 + (7 * i + 3 * f) % 24)
coffin(on_ice(7.6, -1.0) @ Matrix.Rotation(radians(-4), 4, 'Z'), 'Bob_Ride', 4); coffin(on_ice(18.5, 1.5) @ Matrix.Rotation(radians(5), 4, 'Z'), 'Bob_Ride', 14); coffin(on_ice(31, -1.2), 'Bob_Ride', 20, lod='LOD1')
coffin(on_ice(43) @ Matrix.Translation((0, -4.5, 0)), 'Bob_Jump', 15, lod='LOD1')
c_ = road(23, 6.4)[0]; coffin(facing(c_, CAM, yaw=180 - 10), 'Bob_Crash', 19); HOLES.append((23, 6.4, 4.4))
for m, o, clip, f, yaw in ((12.2, 2.6, 'Surfer_CamelSpin', 3, 0), (12.6, -2.7, 'Surfer_Slide', 4, 20), (22.5, -2.3, 'Surfer_CamelSpin', 19, 0), (23.6, 2.4, 'Surfer_Slide', 9, -30), (34, 1.9, 'Surfer_CamelSpin', 5, 0), (36, -2.2, 'Surfer_Slide', 14, 60), (3.0, 2.5, 'Surfer_Slide', 6, 12)):
    M = on_ice(m, o); M = M @ Matrix.Rotation(radians(yaw), 4, 'Z'); rider(M, clip, f); HERO.append((M.translation + Z, .8))
place(still(SL, 'JudgeDesk_Mesh', 'Judges_Score', int(os.getenv('JF', '48'))), CM @ Matrix.Translation((0, .30, 2.18)) @ Matrix.Rotation(pi, 4, 'Z'))
crowd(int(os.getenv('KIDS', '170')), HOLES, HERO, near=8, far=66)
views('slip-and-slide')
