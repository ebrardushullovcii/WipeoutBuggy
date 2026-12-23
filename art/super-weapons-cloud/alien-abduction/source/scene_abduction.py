"""Mum has come to fetch him, and brought the vacuum. Run by stage.py."""
FROM = os.getenv('FROM') or HOME                     # another folder with the .blend files, to compare versions
AB = FROM + '/alien-abduction.blend'
COMPARE = os.getenv('COMPARE')                       # the camera of the Sharknado picture, or a step back so the phone is in it too
if COMPARE: stretch(3, 430, look=(15, 1.5, 3.6), up=6.0)
else: stretch(3, 430, back=13.8, side=3.2, up=7.2, look=(13, .6, 4.1))
with D.libraries.load(FROM + '/surfer-abducted.blend') as (x, y): y.actions = ['Surfer_Abducted']
look('kip', 'Run', 1)                                   # fills the list of clips
_ac['Surfer_Abducted'] = y.actions[0]
PHONE = CM @ Matrix.Translation((0, 2.37, .50))
place(still(AB, 'MumPhone_Mesh', 'MumPhone_Idle', 12), PHONE); place(still(AB, 'MumPhone_HitchArms'), PHONE)
q = random.Random(3); HERO = []; HOLES = []
for m, s_, k, f, yaw in ((25 if COMPARE else 21.5, -6.0, 1.0, 5, 10), (40, 7.5, 1.0, 26, -8)):
    p = road(m, s_)[0]; M = facing(p, CAM, yaw=yaw) @ Matrix.Scale(k, 4)
    for mesh in ('Mothership_Mesh', 'Mothership_Beam'): place(still(AB, mesh, 'Mothership_Loop', f), M)
    HERO.append((p + Z * 11, 5.0)); HOLES += [(m, s_, 5.0), (m - 5, s_ + 1.2, 4.2)]
    for c in range(8):                                  # the eight places on the way up
        B_, h = bone_at(AB, 'Mothership_Rig', 'Mothership_Loop', f, 'catch_%d' % (c + 1)); W_ = M @ B_ @ Matrix.Translation(h)
        kid(W_ @ Matrix.Translation(Z * .5), 'Surfer_Abducted', 1 + (f + c * 5) % 24)
    for i in range(14):                                 # and those whose feet have just left the ground
        w = math.atan2(CAM.y - p.y, CAM.x - p.x) + q.uniform(-1.9, 1.9); r_ = q.uniform(6.5, 7.9); g = on(p.x + cos(w) * r_, p.y + sin(w) * r_, q.uniform(1.0, 2.6)); d = g - p
        kid(Matrix.Translation(g) @ Matrix.Rotation(math.atan2(d.y, d.x) + pi / 2 + q.uniform(-.4, .4), 4, 'Z'), 'Surfer_Abducted', 1 + q.randrange(24))
crowd(180, HOLES, HERO, near=8, far=66)
HI = on(*(j - d2 * 21).xy, 0)
views('abduction', high=50)
