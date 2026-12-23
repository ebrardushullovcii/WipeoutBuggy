# The snowmen have sneezed, and the cold goes round: from nose to nose, three times in a row. Same road, light and crowd as the super weapons. Run by shot.py
GL = ROOT_ + '/its-catching.blend'; EP = os.path.join(ROOT_, '..', 'strike', 'work', 'evolved-parts.blend'); FX = AR + '/more-weapons/frost-exhaust.blend'; stretch(3, int(os.getenv('I0', '450')), back=8.6, side=2.2, up=4.3, look=(11, .5, 1.5)); q = random.Random(7); HERO = []; HOLES = []
RZ = lambda a: Matrix.Rotation(radians(a), 4, 'Z'); TL = lambda *p: Matrix.Translation(p); far_ = lambda M: (M.translation - CAM).length
def kid(M, clip, f): place(look(deal(M.translation, _kq), clip, f, 0 if far_(M) < 26 else 1, False), M)
def germ(M, clip, f, hat):
    lod = far_(M) > 30
    for n in ('Germ', 'Germ_Hat_%d' % hat): place(still(GL, n + '_LOD1' if lod else n + '_Mesh' if n == 'Germ' else n, clip, f), M)
    HERO.append((M.translation + Z * .9, 1.0))
def spot(m, s, yaw=0): M = facing(road(m, s)[0], CAM, yaw=yaw); HOLES.append((m, s, 1.3)); return M
def ice(M):
    for n in ('IceBlock_Snow', 'IceBlock_Ice'): place(still(FX, n), M)
def frozen(M, f=1): kid(M, 'Surfer_Frozen', f); ice(M); HERO.append((M.translation + Z, .9))
def nose(m, s, yaw, f, hat): M = spot(m, s, yaw); frozen(M); germ(M @ TL(0, -1.20, .78) @ RZ(180), 'Germ_Nose', f, hat)
def hop(m, s, up, yaw, f, hat): M = spot(m, s, yaw); germ(TL(0, 0, up) @ M, 'Germ_Leap', f, hat)
nose(7.2, -4.4, 66, 12, 1); nose(10.6, 1.6, -64, 16, 2); nose(15.5, -3.4, 70, 20, 1); nose(20.5, 2.6, -75, 9, 3); nose(23, -4.6, 80, 14, 2)
hop(9.6, -1.6, 1.5, -14, 12, 2); hop(14.4, -.2, 1.8, 20, 11, 3); hop(18.5, 5.4, 1.5, -20, 14, 1); hop(25, -.8, 1.8, 10, 12, 2)
germ(spot(6.2, 4.6, -20), 'Germ_Idle', 7, 3); germ(spot(13, -7.2, 24), 'Germ_Idle', 30, 1)
M = spot(5.0, -7.4, 52); kid(M, 'Surfer_Achoo', 19); germ(M @ TL(0, -1.8, 0), 'Germ_Pop', 6, 1)
for m, s, f in ((10.2, 5.4, 4), (11.4, -5.4, 9), (15, 3.4, 14), (17, .8, 2), (18.6, -6.6, 11), (24, 5.6, 6), (27, -4.6, 17)): kid(spot(m, s, q.uniform(-30, 30)), 'Surfer_Shiver', f)
for m, s in ((12.8, 6.6), (19.5, -1.4), (22, -8.4), (28, 3.6)): frozen(spot(m, s, q.uniform(-40, 40)))
for s, c, f in ((1, 'Sniffle', 19), (-1, 'Sneeze', 13)):
    M = CM @ TL(s * .56, 1.835, .78); place(still(EP, 'Snowman_Mesh', 'Snowman_' + c, f), M); B_, h = bone_at(EP, 'Snowman_Rig', 'Snowman_' + c, f, 'head'); place(still(GL, 'Passenger_Mesh', 'Passenger_' + c, f), M @ B_)
crowd(int(os.getenv('KIDS', '120')), HOLES, HERO, near=15, far=66)
views('its-catching')
