"""Walkabout has found a group, and a second one is on his way to the next. Run by stage.py."""
FILE = HOME + '/walkabout.blend'
stretch(3, 430, back=10.5, side=3.0, up=6.2, look=(12, -.2, 2.6))
q = random.Random(5); HERO = []; HOLES = []; SIZE = 1.625              # level 5: 6.5 m Radius


def crawl(m, side, clip, f, yaw, size=SIZE):
    p = road(m, side)[0]; w = math.atan2(CAM.y - p.y, CAM.x - p.x) + radians(yaw); M = lay(p + Z * .03, V((cos(w), sin(w), 0)), 5) @ Matrix.Scale(size, 4); place(still(FILE, 'Walkabout_Mesh', clip, f), M); return p, M


p, M = crawl(14.5, -2.6, 'Walkabout_Gulp', 11, 24); HERO.append((p + Z * 3.4, 2.6)); HOLES += [(14.5, -2.6, 7.0), (21, -4.2, 2.0)]
for i, (a, r_) in enumerate(((-34, 3.35), (52, 3.0), (84, 3.3), (118, 3.0), (-70, 3.1), (-104, 3.4), (168, 3.2))):        # swept round on the water
    e = V((sin(radians(a)), -cos(radians(a)), 0)); g = M @ (e * r_ + Z * .16); c_ = M @ V((0, 0, .16)); kid(facing(g, c_, yaw=q.uniform(-25, 25)), 'Surfer_Swirled', 1 + i * 3)
B_, h = bone_at(FILE, 'Walkabout_Rig', 'Walkabout_Gulp', 11, 'mouth')
for i, (x, y, z, rx, rz) in enumerate(((.35, -.55, .35, 60, 20), (-.55, -1.5, .5, -50, 200), (.6, -2.2, -.2, 80, 100))):        # and in they go
    kid(Matrix.Translation(M @ B_ @ (h + V((x, y, z)))) @ Matrix.Rotation(radians(rz), 4, 'Z') @ Matrix.Rotation(radians(rx), 4, 'X'), 'Surfer_Dropped', 2 + i * 4)
p, M = crawl(34, 7.0, 'Walkabout_Roam', 12, -34); HERO.append((p + Z * 3, 3.0)); HOLES.append((34, 7.0, 7.2))
crowd(170, HOLES, HERO, near=7, far=62)
views('coast', lens=28)
