"""And back out over the crowd. Run by stage.py."""
exec(open(HERE + '/scene_gulp.py', encoding='utf8').read().split('HERO = []')[0].replace("'Gulp_Mesh', 'Gulp_Idle_4', 1", "'Gulp_Mesh', 'Gulp_Burp', 23").replace("look=(10, .2, 2.0)", "look=(11, -.4, 2.6)"))
for j in (2, 3): place(still(GU, 'Gulp_Head_%d' % j, 'Gulp_Burp', 23), BIRD)
M, _g = neck(1, 9, -4.6, 24, 'GulpNeck_Burp', size=1.0); B_, h = bone_at(GU, 'GulpNeck_Rig', 'GulpNeck_Burp', 24, 'head')
beak_ = M @ B_ @ (h + V((0, -.36, -.12)) * 3.2); aim_ = road(13, -8.5)[0] + Z * 1.8
BL = facing(beak_, aim_, pitch=math.degrees(math.atan2(beak_.z - aim_.z, (aim_ - beak_).length))); place(still(GU, 'BurpBlast_Mesh', 'Burp_Blast', 15), BL)
w_ = beak_ + (aim_ - beak_).normalized() * 1.0 + Z * 2.6 - n2 * 2.6; place(still(GU, 'BurpWord_Mesh', 'Burp_Word', 15), facing(w_, CAM, pitch=6) @ Matrix.Scale(1.25, 4))
q = random.Random(5); HERO = [(beak_, 1.6), (w_, 2.5)]
for i, (u, r_, a) in enumerate(((3.6, 1.9, 100), (5.4, 2.7, 60), (6.6, 3.0, 130), (8.2, 2.2, 20), (8.6, 2.9, 85))):
    p = BL @ V((r_ * math.cos(radians(a)), -u, r_ * .8 * math.sin(radians(a)))); kid(facing(p, CAM, yaw=q.uniform(-60, 60), pitch=q.uniform(-30, 40), roll=q.uniform(-60, 60)), 'Surfer_Burped', 1 + 5 * i); HERO.append((p, 1.0))
HOLES = [(6, 0, 4)]
crowd(165, HOLES, HERO, near=10, far=62)
views('burp', lens=27)
