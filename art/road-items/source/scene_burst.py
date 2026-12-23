"""The big bag has just burst, and there is a smaller one inside. Run by stage.py."""
exec(open(HERE + '/scene_common.py', encoding='utf8').read())
stretch(3, 430, back=9.4, side=3.0, up=5.6, look=(11, .6, 1.9))
CAM = CAM + (V((j.x, j.y, CAM.z)) - CAM) * .1
p = road(13, -.2)[0]; bag_at = facing(p, CAM, yaw=-10)
piece(NB, STUFF_MESH, 'HandbagBig_Burst', 19, bag_at); piece(NB, ('HandbagSmall_Mesh',), 'HandbagSmall_PopOut', 9, bag_at)
ring_of(bag_at, [(a, 4.6 + .7 * (i % 3)) for i, a in enumerate(range(100, 262, 13))], 'Cheer', 3)
ring_of(bag_at, [(a, 4.8) for a in (-82, -66, 68, 84)], 'Cheer', 8)
crowd(150, [(13, -.2, 6.6)], [(p + Z * 2.4, 3.4)], near=18, far=66)
HI = on(*p.xy, 0)
views('burst', high=20)
