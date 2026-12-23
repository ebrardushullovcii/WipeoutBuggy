"""Close to the crowd that pulls at the handbag from both sides. Run by stage.py."""
exec(open(HERE + '/scene_common.py', encoding='utf8').read())
stretch(3, 430, back=9.4, side=3.0, up=5.6, look=(16.5, 0, 1.5))
p = road(16.5, 0)[0]; d_ = V((CAM.x - p.x, CAM.y - p.y, 0)).normalized()
CAM = p + d_ * 9.2 + d_.cross(Z) * 1.6; CAM = on(CAM.x, CAM.y, 2.5); TGT = p + Z * 1.45
bag_at = facing(p, CAM, yaw=-12); piece(NB, BAG_MESH, 'HandbagBig_Tug', 8, bag_at)
ring_of(bag_at, [(a, outline(a) + .42) for a in (-98, -74, 74, 100, 128, 156, -156, -128)], 'Surfer_Tug')
ring_of(bag_at, [(a, 3.4 + .4 * (i % 2)) for i, a in enumerate((-112, -86, 88, 114, 140, 166, -165, -138))], 'Attack', 5)
crowd(110, [(16.5, 0, 4.6), (12, 0, 5)], [(p + Z * 1.6, 2.4)], near=19, far=60)
HI = on(*p.xy, 0)
views('tug', lens=30, high=20)
