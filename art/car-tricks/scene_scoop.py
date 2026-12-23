"""Everybody wants the giant scoop, and the truck drives on. Run by photo.py."""
with D.libraries.load(TUG) as (x,y):y.actions=['Surfer_Tug']
look('kip','Run',1);_ac['Surfer_Tug']=y.actions[0];p=road(16.5,0)[0];d_=V((CAM.x-p.x,CAM.y-p.y,0)).normalized();CAM=p+d_*9.4+d_.cross(Z)*1.6;CAM=on(CAM.x,CAM.y,3.3);TGT=p+Z*1.7+d_.cross(Z)*-.5
M=facing(p,CAM,yaw=-6);place(still(SCOOP,'Giant Scoop 2'),M);ring_of(M,[(a,1.36+.42) for a in (-104,-72,68,100,132,164,-164,-134)],'Surfer_Tug');ring_of(M,[(a,3.3+.4*(i%2)) for i,a in enumerate((-118,-88,84,112,142,170,-168,-142))],'Attack',5)
far,a_=road(24,8.6);truck(AR+'/ice-cream-truck/ice-cream-truck.blend','ICE CREAM TRUCK','dj-coconut',lay(far,(road(29,9.6)[0]-far)))
crowd(70,[(16.5,0,4.8),(12,0,5),(24,8.6,3.8)],[(p+Z*2.2,2.6),(far+Z*1.5,2.6)],near=20,far=60);HI=on(*p.xy,0);views('scoop',lens=30,high=20)
