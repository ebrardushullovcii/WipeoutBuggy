"""The bag hits the road in the middle of the crowd, and Big Phony stands behind it with his arm still up. Run by stage.py."""
exec(open(HERE + '/scene_common.py', encoding='utf8').read())
exec(open(HERE + '/scene_phony.py', encoding='utf8').read())
c, a = square(4); r_ = random.Random(5)
line_ = min((p for k in range(1, 5) for p in line(k) if 24 < (p - c).length < 40), key=lambda p: abs((p - c).length - 30)); drop_ = on(line_.x, line_.y)
yaw = math.degrees(math.atan2(drop_.y - c.y, drop_.x - c.x)) + 90
at_ = lambda ang, d: V((c.x + d * math.sin(radians(ang + yaw)), c.y - d * math.cos(radians(ang + yaw)), 0))
tower_at(c, yaw, 5, 0, 'BagThrow', 1.62)
far_ = (drop_ - c).length; CAM = at_(9, far_ + 10.5); CAM = on(CAM.x, CAM.y, 2.5)
prune(CAM, 75)
bag_m = facing(drop_, CAM, yaw=-14); place(still(NB, 'HandbagBig_Mesh', 'HandbagBig_Land', 8), bag_m)
spots = []
for i in range(4000):
    if len(spots) >= 70: break
    d, w_ = 3.0 + 15 * r_.random() ** .8, r_.uniform(0, tau); p = on(drop_.x + d * math.cos(w_), drop_.y + d * math.sin(w_)); near = (p - CAM).length
    if near < 6.5 or any((p - q_).length < 1.35 for q_ in spots): continue
    side = V((p.x - CAM.x, p.y - CAM.y, 0)).normalized(); mid = V((drop_.x - CAM.x, drop_.y - CAM.y, 0)).normalized()
    if near < 11 and side.dot(mid) > .955: continue                      # the bag stays free
    spots.append(p); w = math.atan2(drop_.y - p.y, drop_.x - p.x) + pi / 2 + r_.uniform(-.15, .15)
    kid(Matrix.Translation(p) @ Matrix.Rotation(w, 4, 'Z'), 'Cheer' if d < 6 and r_.random() < .7 else 'Run', 1 + r_.randrange(18))
TGT = drop_ + Z * 5.7 + (c - drop_).normalized().cross(Z) * 1.6; HI = drop_; d2 = (V((CAM.x, CAM.y, 0)) - V((c.x, c.y, 0))).normalized()
views('landing', lens=23, high=24)
