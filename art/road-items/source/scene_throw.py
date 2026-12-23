"""He has just let go of the big handbag, and the crowd runs to where it will land. Run by stage.py."""
exec(open(HERE + '/scene_common.py', encoding='utf8').read())
exec(open(HERE + '/scene_phony.py', encoding='utf8').read())
c, a = square(4); yaw = math.degrees(a) - 16; r_ = random.Random(8)
at_ = lambda ang, d: V((c.x + d * math.sin(radians(ang + yaw)), c.y - d * math.cos(radians(ang + yaw)), 0))      # angle and distance from him, 0 is his front
tower_at(c, yaw, 5, 0, 'BagThrow', 1.56)
CAM = at_(26, 37); CAM = on(CAM.x, CAM.y, 4.4)
drop_ = at_(2, 21); drop_ = on(drop_.x, drop_.y)
fly_ = at_(-1, 17.5); fly_.z = c.z + 9.4
place(still(NB, 'HandbagBig_Mesh', 'HandbagBig_Fly', 2), Matrix.Translation(fly_) @ Matrix.Rotation(radians(yaw + 14), 4, 'Z'))
spots = []
for i in range(4000):
    if len(spots) >= 92: break
    an, d = r_.uniform(-62, 58), r_.uniform(9.5, 30); p = at_(an, d); p = on(p.x, p.y); near = (p - CAM).length
    if near < 7.5 or (p - drop_).length < 2.6 or any((p - q_).length < 1.45 for q_ in spots): continue
    side = V((p.x - CAM.x, p.y - CAM.y, 0)).normalized(); mid = V((c.x - CAM.x, c.y - CAM.y, 0)).normalized()
    if near < 13 and side.dot(mid) > .955: continue                      # nobody right in front of the camera
    spots.append(p); w = math.atan2(drop_.y - p.y, drop_.x - p.x) + pi / 2 + r_.uniform(-.2, .2); close = (p - drop_).length < 8
    kid(Matrix.Translation(p) @ Matrix.Rotation(w, 4, 'Z'), 'Cheer' if close and r_.random() < .6 else 'Run', 1 + r_.randrange(18))
TGT = c.lerp(drop_, .30); TGT.z = c.z + 9.6; HI = drop_; d2 = (V((CAM.x, CAM.y, 0)) - V((c.x, c.y, 0))).normalized()
views('throw', lens=24, high=30)
