# Rush hour around the car, road 3. Run by stage.py. Level 5 on the same spot: eight bubbles with a surfer in each
BW = EVO + '/bubble-wrap.blend'; BB = AR + '/more-weapons/bubble-blower.blend'; stretch(3, int(os.getenv('I0', '430')), back=9.4, side=2.9, up=4.9, look=(9, 1.0, 1.9)); q = random.Random(6); HERO = []; HOLES = [(0, 0, 4.4)]
TM = CM @ Matrix.Translation((-.76, -1.24, 1.165)) @ Matrix.Rotation(radians(32), 4, 'Z')
for n in ('Tuba_Horn', 'Tuba_Bell', 'Tuba_Puffer', 'Tuba_Tail', 'Tuba_Fin_L', 'Tuba_Fin_R'): place(still(BB, n, 'Tuba_Blow', 12), TM)
def smoothstep_(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def bubble(m, s_, z, i, yaw=0):
    p = road(m, s_)[0] + Z * z; M = facing(p, CAM, yaw=yaw)
    for n in ('Bubble_Shell', 'Bubble_Sticker'): place(still(BB, n), M @ Matrix.Translation((0, 0, -1.3)))
    place(look(deal(p, _kq), 'Surfer_Bubble', (1, 13, 25, 37)[i % 4], 0, False), M @ Matrix.Rotation(radians((-12, 20, -25, 8)[i % 4]), 4, 'Z')); HERO.append((p, 1.3))
if L5:
    for i, (m, s_, z) in enumerate(((7.5, 4.6, 3.0), (9, -3.6, 3.6), (12, 1.2, 4.6), (15, 6.6, 4.6), (16, -6.8, 5.6), (20, 3.4, 6.8), (22, -2.6, 7.2), (27, 8.6, 7.6))): bubble(m, s_, z, i, (-14, 16, 5, -20, 20, -8, 0, 10)[i])
else:
    for n in ('Wrap_Film', 'Wrap_Tape', 'Wrap_Labels', 'Wrap_Bumps_1', 'Wrap_Bumps_2', 'Wrap_Bumps_3'): place(still(BW, n, 'Wrap_Hit_Front', 5), CM)
    for i, (m, s_, z) in enumerate(((15, 7.0, 4.6), (17, -5.2, 5.4), (23, 2.8, 7.4))): bubble(m, s_, z, i, (-14, 16, 5)[i])
    # against the skin, on their way back, and down. Angle from straight ahead, frame, how far around the middle of the car
    def boing(az, f, dz=0, extra=0):
        a = radians(az); d = V((sin(a), -cos(a), 0)); r_ = 1 / sqrt((d.x / 2.60) ** 2 + (d.y / 3.20) ** 2) * .985 + .20 + extra + (.55 * (1 - smoothstep_(.60, .97, cos(a))) if f < 8 else 0); w = CM @ (d * r_); p = on(w.x, w.y); M = facing(p + Z * dz, CM.translation); place(look(deal(p, _kq), 'Surfer_Boing', f, 0, False), M); v = p - CM.translation; HOLES.append((v.dot(-(CM.to_3x3() @ Y)), v.dot(-(CM.to_3x3() @ X)), 1.2)); return p
    for az, f, dz in ((-8, 5, .25), (24, 5, 0), (-52, 5, .1), (58, 5, .15), (112, 5, 0), (-118, 5, .1)): boing(az, f, dz)
    for az, f in ((-30, 13), (42, 14), (88, 13), (-88, 14)): boing(az, f)
    for az, f in ((8, 24), (74, 27), (-72, 22), (134, 25)): boing(az, f, 0, .5)
S.cycles.transparent_max_bounces = 32      # a view through the bubble crosses many skins
crowd(200, HOLES, HERO, near=-1 if not L5 else 6, far=60, width=9.5, seed=5)
views('bubble-wrap-level-5' if L5 else 'bubble-wrap', lens=27)
