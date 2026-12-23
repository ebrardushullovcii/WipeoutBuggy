# Three dizzy boards on the coast: one hovers in the crowd, one is sick already, one is on his way out. Run by stage.py
DB = HOME + '/dizzy-board.blend'; WP = AR + '/weapons-and-items/weapons.blend'; q = random.Random(4)
stretch(2, 300, back=9.4, side=3.0, up=5.6, look=(14, 1.0, 1.9)); HERO = []; HOLES = []


def tilted(p, lean, yaw=0):       # lies flat, face up. Lean it towards the camera, chin first
    d_ = CAM - p; return Matrix.Translation(p) @ Matrix.Rotation(math.atan2(d_.y, d_.x) + pi / 2 + radians(yaw), 4, 'Z') @ Matrix.Rotation(radians(lean), 4, 'X')


def board(m, side, clip, frame, lean, h=3.0, yaw=0, wind=1, lod='Mesh'):
    g = road(m, side)[0]; p = g + Z * h; place(still(DB, 'DizzyBoard_' + lod, clip, frame), tilted(p, lean, yaw)); HERO.append((p, 2.5))
    if not wind: return
    place(still(DB, 'DizzyWind_' + lod, 'Wind_Blow', frame), lay(g, V((CAM - g).xy.to_3d()).normalized(), 3.5)); HOLES.append((m, side, 4.5))
    for i in range(9):            # whoever comes near
        a = tau * i / 9 + .35 * m; r = 4.9 + .9 * (i % 3); w_ = g + V((cos(a) * r, sin(a) * r, 0)); w_.z = height(w_.x, w_.y) + (1.5, 2.7, 1.9, 3.4)[i % 4]
        if (w_ - CAM).length < 12 or (w_ - j).length < 4.5 or hides(w_ + Z, HERO): continue
        kid(facing(w_, g, yaw=-35), 'Surfer_BlownAway', 1 + 5 * i); HERO.append((w_, .7))


board(10.8, -3.2, 'Dizzy_Hover', 4, 47); board(27, -4.5, 'Dizzy_Sick', 9, 50, yaw=8); board(11, 7.4, 'Dizzy_Fly', 2, 52, h=3.4, wind=0)
place(lib(WP)['Catcher_Spring'].data, CM @ Matrix.Translation((0, 1.0, 2.24))); place(lib(WP)['Catcher_Glove'].data, CM @ Matrix.Translation((0, 1.0, 2.60)))
crowd(int(os.getenv('KIDS', '170')), HOLES, HERO, near=7, far=60)
views('dizzy-board')
