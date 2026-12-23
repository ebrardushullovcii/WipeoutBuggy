# Seven thieves at work on road 3, from the driving camera. Run by tools/gulls-crabs/stage.py finders-keepers
FK = HOME + '/finders-keepers.blend'
stretch(3, 430, back=9.0, side=4.6, look=(7, .8, 2.45), up=3.9); HERO = []; HOLES = []
for part in ('FryBox_Base', 'FryBox_Carton_Mesh', 'FryBox_HitchArms', 'FryBox_Spoon', 'FryBox_SpoonPost', 'Guard_Mesh', 'Guard_Disguise', 'FryBox_Loot'):
    place(still(FK, part, 'FryBox_Guard', 14), CM @ Matrix.Translation((0, 2.38, .50)))


def head(clip, f):
    """Where the head bone of a surfer is, for the steam"""
    look('kip', clip, f, 1, False); a = lib(CROWD)['surfer-kip_LOD1'].find_armature(); q = _ac[clip]
    a.animation_data.action = q; a.animation_data.action_slot = q.slots[0]
    for b in a.pose.bones: b.matrix_basis = Matrix()
    LAB.frame_set(f); p = a.evaluated_get(LAB.view_layers[0].depsgraph).pose.bones['head']; r = p.bone.matrix_local
    return p.matrix @ r.inverted() @ Matrix.Translation(r.translation)


def thief(p, to, clip, f, loot=None, yaw=0, roll=0, k=1.):
    M = facing(p, to, yaw=yaw, roll=roll) @ Matrix.Scale(k, 4); place(still(FK, 'Thief_Mesh', clip, f), M); HERO.append((p, 1.1))
    if loot: place(still(FK, 'Loot_' + loot.title(), clip, f), M)


def owner(m, s, name, clip, f, yaw=0, steam=9):
    p = road(m, s)[0]; M = facing(p, CAM, yaw=yaw); place(look(name, clip, f, 0, False), M); HOLES.append((m, s, 1.5)); HERO.append((p + Z, .7))
    if steam: place(still(FK, 'Fury_Mesh', 'Fury_Steam', steam), M @ head(clip, f))
    return M


up = lambda m, s, h: road(m, s)[0] + Z * h
# the chases, towards the camera
thief(up(3.0, -1.5, 3.75), CAM, 'Thief_Haul', 4, 'kip', 14, -6); owner(4.9, -1.5, 'kip', 'Surfer_ChaseBoard', 4, 4)
thief(up(9.0, -6.4, 4.5), CAM, 'Thief_Haul', 10, 'coco', -24, 8); owner(10.2, -5.6, 'coco', 'Surfer_ChaseFist', 9, -12, 14)
thief(up(9.6, 7.2, 4.4), CAM, 'Thief_Haul', 7, 'june', 26, -8); owner(10.4, 6.3, 'june', 'Surfer_ChaseBoard', 10, 22, 4)
# caught in the act
M = owner(8.2, 2.6, 'luna', 'Surfer_Robbed', 5, 12, 0); thief(M.translation + Z * 3.10, CAM, 'Thief_Grab', 9, 'luna', 14, 6)
owner(12.5, 3.6, 'finn', 'Surfer_Robbed', 14, -6, 0)
# and the next ones on their way in
thief(up(15.5, 4.8, 6.0), CAM, 'Thief_Haul', 14, 'finn', -14, 6); thief(up(15, -1.2, 6.5), CAM, 'Thief_Dive', 4, None, 24, 12); thief(up(19, 9.6, 6.8), CAM, 'Thief_Fly', 7, None, -30, -10)
crowd(170, HOLES, HERO, near=15, far=70)
shots([('in-the-game', CAM, TGT, 30, -.35)])
