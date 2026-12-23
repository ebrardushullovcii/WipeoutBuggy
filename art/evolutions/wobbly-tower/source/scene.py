# One tower sways into the crowd, another one has just come down. Road 3, from the driving camera. Run by tools/gulls-crabs/stage.py wobbly-tower
WT = HOME + '/wobbly-tower.blend'
stretch(3, 430, back=9.0, side=4.6, look=(7, .6, 2.45), up=3.9); HERO = []; HOLES = []
CREW = AR + '/more-weapons/crab-crew.blend'
for part in ('Toolbox_Chest', 'Toolbox_Tools', 'Toolbox_HitchArms', 'Toolbox_Drawer_1', 'Toolbox_Drawer_2', 'Toolbox_Drawer_3'):
    place(still(CREW, part, 'Toolbox_Out', 14), CM @ Matrix.Translation((0, 2.40, .50)))


def tower(m, s, clip, f, yaw=0, room=1.6):
    p = road(m, s)[0]; M = facing(p, CAM, yaw=yaw); place(still(WT, 'WobblyTower_Mesh', clip, f), M); HOLES.append((m, s, room)); [HERO.append((p + Z * h, .7)) for h in (1, 2.4, 3.8)]
    return M


def victim(p, name, clip, f, yaw):
    place(look(name, clip, f, 0, False), facing(on(p.x, p.y), CAM, yaw=yaw))


tower(4.4, -1.1, 'Tower_Wobble', 1, 4)
for m, s in ((8, -.6), (11, 0), (14, .8), (17.5, 1.6)): HOLES.append((m, s, 1.5))  # nobody right behind it, so that it stands out
# the second one lies across the road, with everybody under it on the way down
M = tower(9.0, -7.6, 'Tower_Fall', 22, 0, 1.2)
for i, (x, y, n, c, f) in enumerate(((1.0, -.9, 'bo', 'Surfer_Blasted', 4), (2.1, 1.1, 'finn', 'Surfer_Bonked', 12), (3.2, -1.0, 'coco', 'Surfer_Bonked', 16), (4.3, 1.0, 'kip', 'Surfer_Blasted', 9), (5.4, -.6, 'june', 'Surfer_Bonked', 9))):
    w = M @ V((x, y, 0)); victim(w, n, c, f, 40 * i)
for m, s in ((9, -6.4), (9, -5), (9, -3.6), (9, -2.4)): HOLES.append((m, s, 1.7))
tower(15, 6.6, 'Tower_Wobble', 27, -14)
crowd(190, HOLES, HERO, near=13, far=70)
shots([('in-the-game', CAM, TGT, 30, -.35)])
