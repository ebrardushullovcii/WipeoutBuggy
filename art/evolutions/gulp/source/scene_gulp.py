"""Lunch: one is just being picked, one still kicks, one is on his way down. Run by stage.py."""
GU = HOME + '/gulp.blend'
stretch(3, 430, back=8.6, side=2.6, up=5.0, look=(9, .2, 2.5))
with D.libraries.load(HOME + '/surfer-gulped.blend') as (x, y): y.actions = ['Surfer_Gulped', 'Surfer_Burped']
look('kip', 'Run', 1)
for a in y.actions: _ac[a.name.split('.')[0]] = a
BIRD = CM @ Matrix.Translation((0, .28, 2.18)) @ Matrix.Rotation(pi, 4, 'Z')
place(still(GU, 'Gulp_Mesh', 'Gulp_Idle_4', 1), BIRD)
GUEST = Matrix((X, -Z, Y)).transposed().to_4x4()


def neck(spot, m, s_, frame, clip_='GulpNeck_Swallow', size=None):
    """From its place on the bird towards a point on the road. Frame 7 closes 7.3 m out and 1.5 m lower"""
    a = (BIRD @ lib(GU)['Gulp_Spot_%d' % spot].matrix_local).translation; t = road(m, s_)[0] + Z * 1.5; v = t - a; flat = V((v.x, v.y, 0)); k = size or flat.length / 7.3
    M = Matrix.Translation(a) @ Matrix.Rotation(math.atan2(v.y, v.x) + pi / 2, 4, 'Z') @ (Matrix.Rotation(math.atan2(-1.5 * k - v.z, flat.length), 4, 'X') if size is None else Matrix()) @ Matrix.Scale(k, 4)
    place(still(GU, 'GulpNeck_Mesh', clip_, frame), M)
    B_, h = bone_at(GU, 'GulpNeck_Rig', clip_, frame, 'gulp'); return M, M @ B_ @ Matrix.Translation(h) @ GUEST


HERO = []; HOLES = [(6, 0, 3)]
for spot, m, s_, frame, size, step in ((2, 4.4, -5.0, 8, None, 3), (1, 7.0, 1.2, 13, 1.0, 10), (3, 4.0, 5.0, 21, 1.0, 0)):
    M, G_ = neck(spot, m, s_, frame, size=size); HOLES.append((m, s_, 1.6)); HERO.append((G_.translation, 1.2))
    if step: k_ = G_.to_scale().x; kid(G_ @ Matrix.Scale(1 / k_ if k_ else 1, 4) @ Matrix.Scale(.92 * k_, 4), 'Surfer_Gulped', step)
for m, s_, c, f, yaw in ((10.4, -1.6, 'Surfer_Pecked', 4, 10), (9.2, 3.4, 'Surfer_Pecked', 9, -10)): p = road(m, s_)[0]; kid(facing(p, CAM, yaw=yaw), c, f); HOLES.append((m, s_, .8))
crowd(150, HOLES, HERO, near=9, far=62)
views('gulp', lens=27)
