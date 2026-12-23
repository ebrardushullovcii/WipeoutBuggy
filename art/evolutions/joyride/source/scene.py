"""Joyride drives home with a full net, and further back he tips one out. Run by stage.py."""
FILE = HOME + '/joyride.blend'
exec(open(HOME + '/source/views.py', encoding='utf8').read().split('LOAD = ')[1].split('\n\n')[0].join(('LOAD = ', '')))      # who sits where in the net
stretch(3, 430, back=9.0, side=3.4, up=4.6, look=(12, .3, 4.3))
more_clips(HOME + '/surfer-netted.blend')
q = random.Random(5); HERO = []; HOLES = []


def fly(m, side, up, clip, f, yaw, pitch=0):
    p = road(m, side)[0]; M = facing(p + Z * up, CAM, yaw=yaw, pitch=pitch)
    for mesh in ('Joyride_Mesh', 'Joyride_Net'): place(still(FILE, mesh, clip, f), M)
    HERO.append((p + Z * (up - .2), 2.0)); return p, M


p, M = fly(8.6, -2.5, 5.75, 'Joyride_FlyFull', 4, 24); HERO += [(p + Z * 3.0, 1.9), (p + Z * 1.4, 1.5)]; HOLES.append((8.6, -2.5, 2.2))
for b_, w, clip_, f, r, off in LOAD:
    B_, h = bone_at(FILE, 'Joyride_Rig', 'Joyride_FlyFull', 4, b_); place(look(w, clip_, f, 0, False), M @ B_ @ Matrix.Translation(h + V(off)) @ (Matrix.Rotation(radians(r[2]), 4, 'Z') @ Matrix.Rotation(radians(r[1]), 4, 'Y') @ Matrix.Rotation(radians(r[0]), 4, 'X')))
p, M = fly(20, 4.6, 8.6, 'Joyride_Tip', 19, -48); HERO.append((p + Z * 4.5, 2.2)); HOLES.append((20, 4.6, 3.0))
B_, h = bone_at(FILE, 'Joyride_Rig', 'Joyride_Tip', 19, 'net_4'); out = M @ B_ @ h
for i, (x, y, z) in enumerate(((-.5, .3, -1.0), (.9, -.2, -1.6), (.1, .9, -2.6), (-1.1, -.5, -3.1), (1.3, .6, -3.9), (.2, -1.0, -4.6))):      # everybody out
    kid(Matrix.Translation(out + V((x, y, z))) @ Matrix.Rotation(q.uniform(0, tau), 4, 'Z') @ Matrix.Rotation(q.uniform(-1.6, 1.6), 4, 'X') @ Matrix.Rotation(q.uniform(-.8, .8), 4, 'Y'), 'Surfer_Dropped', 1 + i * 2)
for i in range(7):                                       # and those they land on
    a = tau * i / 7; r_ = 1.2 + 1.3 * (i % 2); g = on(out.x + r_ * cos(a), out.y + r_ * sin(a)); kid(facing(g, CAM, yaw=q.uniform(-60, 60)), 'Surfer_Bonked', 1 + i * 3)
crowd(130, HOLES, HERO, near=13.5, far=60)
views('coast', lens=27)
