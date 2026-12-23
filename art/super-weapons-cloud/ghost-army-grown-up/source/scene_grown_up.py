# The Grown-Up on the coast, at the moment all six start to cry. WHEN=boo shows him while he still thinks it works. Run by shot.py, see README
GU = ROOT_ + '/grown-up.blend'; GA = AR + '/super-weapons/ghost-army.blend'; SW = ROOT_ + '/surfer-swaddled.blend'; BOO = os.getenv('WHEN') == 'boo'; clip_, frame_ = 'GrownUp_BooHoo', (13 if BOO else 42)
stretch(3, 450, back=13.0, side=3.2, up=7.6, look=(16, .5, 4.6)); q = random.Random(4); place(still(GA, 'NightShift_Mesh', 'NightShift_Panic', 5 if BOO else 12), CM @ Matrix.Translation((0, .30, 2.18)) @ Matrix.Rotation(pi, 4, 'Z'))
p = road(26, .8)[0]; d = CAM - p; d.z = 0; M = lay(p, Matrix.Rotation(radians(9), 3, 'Z') @ d, 5)
for n in ('Quilt', 'Faces', 'GrownUp_Prams'): place(still(GU, n, clip_, frame_), M)
# the word of Ghost army, grown up as well
words = Matrix.Translation(p + n2 * (-12.5 if BOO else 12.5) + Z * -1.4 + (CAM - p).normalized() * 2); word = place(still(GA, 'BooHoo_Mesh', 'BooHoo_Pop', 8 if BOO else 14).copy(), facing(words.translation, CAM) @ Matrix.Scale(1.35, 4))
import bmesh
bm = bmesh.new(); bm.from_mesh(word.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 5], context='VERTS'); bm.to_mesh(word.data); bm.free()     # without the small ring of tears, he brings his own
def swaddled(M_, action, f, i):
    l = deal(M_.translation, _kq); place(look(l, action, f, 0 if (M_.translation - CAM).length < 22 else 1, False), M_); wrap = 'Extra_Swaddle_%d' % (i % 6 + 1); place(still(SW, wrap, action, f), M_)
HOLES = [(26, .8, 11.0)]
if BOO:
    for i, (m, s_) in enumerate([(9, -3.4), (10.5, 3.8), (11.5, .4), (13, -6.5), (13.5, 7), (12.6, -2.4), (15, 3), (15.5, -9), (17, 10)]):
        w = road(m, s_)[0]; HOLES.append((m, s_, 1.0)); kid(facing(w, CAM, yaw=q.uniform(-60, 60)), 'Surfer_Spooked', 3 + 3 * i)
else:
    # who heard it: in the wet ring all around him
    spots = [(8.5, -3.6), (9.5, 4.4), (11, .2), (12.5, -6.2), (13, 6.6), (12.2, 2.6), (14.5, -9), (16, 9.6), (20, -12), (22, 13), (15.2, -2.6), (18, 11.8), (19, -9.6), (27, -13), (29, 13.5)]
    for i, (m, s_) in enumerate(spots):
        w = road(m, s_)[0]; lying = i % 3 == 1; HOLES.append((m, s_, 1.0)); swaddled(facing(w, CAM, yaw=q.uniform(60, 120) * (-1) ** i if lying else q.uniform(-35, 35)), 'Surfer_SwaddleRock' if lying else 'Surfer_SwaddleHop', 1 + 4 * q.randrange(9 if lying else 4), i)
crowd(150, HOLES, [(p + Z * 8, 8.0)], near=9, far=62); views('grown-up' + ('-boo' if BOO else ''), ex=-.32)
