# He strains at the lead beside the car, and whoever he catches goes round with him
# PLACE 2 262
FILE_ = ROOT_E + '/walkies.blend'; F = 13; K_ = 1.5; W = weapon('tornado-drift'); p, d, n = road(2, 262); surfers([('Surfer_Spun', f) for f in (1, 7, 13, 19)], big=(1, 15))
tp = on(p - d * 1.2 + n * 2.6); bp = p + d * 10.2 - n * 2.6; way = V((bp.x - tp.x, bp.y - tp.y, 0)).normalized(); TM = Matrix.Translation(tp) @ T(r=(0, 0, yaw(way)), s=K_)
put(evolved(FILE_, 'Walkies_Mesh', 'Fluffy_Loop', F), TM)
# where his seats and the hook are in this frame
c_, o_ = bring(FILE_, lambda q: q.startswith(('Walkies', )) and 'LOD' not in q); rig = next(x for x in o_ if x.type == 'ARMATURE')
for t in rig.animation_data.nla_tracks: t.mute = t.name != 'Fluffy_Loop'
S.frame_set(F); bpy.context.view_layer.update(); rest_ = lambda k: rig.data.bones[k].matrix_local
def at_bone(k, q=None): m = rig.pose.bones[k].matrix; return m.translation if q is None else (m @ rest_(k).inverted()) @ V(q)
SEAT = [at_bone('catch_%d' % (i + 1)).copy() for i in range(8)]; HOOK = TM @ at_bone('lead'); drop(c_)
for i, q in enumerate(SEAT): put(ACTS['Surfer_Spun', (1, 7, 13, 19)[i % 4]], TM @ Matrix.Translation(q) @ T(r=(0, 0, degrees(atan2(q.x, -q.y)) + 30)) @ T(r=(0, (-25, 20, -15, 30)[i % 4], 0), s=1.1 / K_))
for q, r in (((4.2, .4, 5.2), (70, 20, 30)), ((-3.6, -1.6, 3.2), (20, 70, 10)), ((3.4, -1.2, 2.4), (100, -20, 60))): put([BOARD], TM @ T(q, r, 1 / K_) @ T((0, 0, -.9)))
# the buggy turns away, and swings him into the crowd
ba = yaw(-d) - 16; BM_ = buggy(bp, ba, -2, 5, [(piece(W['Washer'], 'Washer_Spin', 6), T((0, .31, 2.18)))]); TOP_ = BM_ @ V((0, .31, 2.18 + .74)); hd = HOOK - TOP_; hd.z = 0; hd.normalize(); KN = Matrix.Translation(TOP_) @ T(r=(0, 0, degrees(atan2(hd.y, hd.x)) - 90)); door = KN @ V((0, .32, .13))
put(evolved(FILE_, 'LeadKnot_Mesh', None, 1), KN)
# taut, with just enough sag to look heavy
N = max(4, round((HOOK - door).length)); sag = lambda u: HOOK.lerp(door, u) - Z * .20 * 4 * u * (1 - u) * .8; LM = evolved(FILE_, 'Lead_Meter', None, 1)
for i in range(N):
    a, b_ = sag(i / N), sag((i + 1) / N); y_ = (b_ - a); x_ = y_.cross(Z).normalized(); z_ = x_.cross(y_).normalized(); put(LM, Matrix.Translation(a) @ Matrix((x_, y_.normalized(), z_)).transposed().to_4x4() @ T(s=(1.35, y_.length * 1.01, 1.35)))
free = lambda q: (q - tp).xy.length > 5.2 and (q - bp).xy.length > 3.6 and ((q - bp).xy.length > 7 or (q - bp).dot(d) < -2)
crowd(p - d * 11, -d, 70, 7.5, 15, keep=free, look=tuple(p), bigs=.07); crowd(p + d * 1.5, d, 26, 8.5, 6.5, keep=lambda q: free(q) and (q - (tp + bp) / 2).length > 1.5, look=tuple(tp), bigs=0)
arc = [on(bp + d * (1.5 + .8 * i) + n * (.02 * i * i - .1 * i)) for i in range(12)]; tracks(arc); dust([on(q + n * U(-.8, .8), .12 + .08 * i) for i, q in enumerate(arc[1:6])], .32)
camera(on(p + d * 19.6 - n * 2.4, 4.6), on(p, 4.9) - n * .6, 21); render()
