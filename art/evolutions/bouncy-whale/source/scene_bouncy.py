"""Belly Flo is asleep and everybody bounces on her, the car too. Run by stage.py. LEVEL5=1 shows today's whale drop from the same camera."""
BW = HOME + '/bouncy-whale.blend'; WD = AR + '/whale-drop/whale.blend'; LEVEL5 = os.getenv('LEVEL5')
stretch(3, 430, back=9.8, side=2.4, up=7.6, look=(17, 1.0, 3.4))
with D.libraries.load(HOME + '/surfer-boing.blend') as (x, y): y.actions = ['Surfer_Boing']
look('kip', 'Run', 1); _ac['Surfer_Boing'] = y.actions[0]
q = random.Random(9); K = 11.5 / 8                      # level 5
p0 = road(20, .4)[0]; M = facing(p0, CAM, yaw=-14) @ Matrix.Scale(K, 4)
if LEVEL5: place(still(WD, 'Whale_Mesh', 'Whale_Drop', 60), M)
else:
    for n in ('BouncyWhale_Mesh', 'BouncyWhale_Bubble'): place(still(BW, n, 'Bouncy_Nap_Loop', 5), M)
HERO = [(p0 + Z * 3.5, 6.5)]; HOLES = [(20, .4, 11.5), (24, .4, 11)]
if not LEVEL5:
    # she has just thrown the car up, nose first
    high = M @ V((2.1, -1.0, 0)); high.z = p0.z + 10.4
    car.matrix_world = Matrix.Translation(high) @ Matrix.Rotation(face_(a2 + pi) - .35, 4, 'Z') @ Matrix.Rotation(radians(-20), 4, 'X') @ Matrix.Rotation(radians(9), 4, 'Y')
    for i, (x_, y_, z_) in enumerate(((3.6, -3.4, 6.9), (-3.3, -2.0, 8.4), (4.6, 1.2, 9.4), (-5.4, .4, 6.6), (8.4, 1.6, 8.6), (6.6, -1.5, 5.8), (-3.0, 4.2, 11.0), (-7.0, -2.6, 5.0), (2.6, -.6, 5.4))):
        kid(facing(M @ V((x_ / K * 1.2, y_, z_ / K)), CAM, yaw=q.uniform(-40, 40), pitch=q.uniform(-25, 25), roll=q.uniform(-35, 35)), 'Surfer_Boing', 1 + (i * 5) % 24)
crowd(120, HOLES, HERO, near=8, far=66)
HI = on(*(j - d2 * 17).xy, 0)
views('level-5' if LEVEL5 else 'bouncy-whale', high=40)
