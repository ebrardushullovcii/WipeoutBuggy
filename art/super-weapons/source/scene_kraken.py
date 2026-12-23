# Eight arms round the car, each at another moment of the trick. Run by shot.py
KR=ROOT_+'/kraken.blend';stretch(int(os.getenv('RD','3')),int(os.getenv('I0','450')),back=11.5,side=3.4,up=7.0,look=(13,1.2,3.0))
place(still(KR,'KrakenKennel_Mesh','KrakenKennel_Throw',6),CM@Matrix.Translation((0,1.60,1.505))@Matrix.Rotation(pi,4,'Z'));q=random.Random(5);HERO=[];HOLES=[]
#      ahead, side of the hole, then where the throw goes, frame of the trick. They stand beside the road and walk the dogs across it
AR_=[(12,-11.5,14.5,-1.2,24),(20.5,12.5,22.5,2.2,30),(30,-12,31.5,-1.5,27),(9.5,13.0,17,20,12),(38,12.5,40,2.5,20),(18,-15,28,-20,39),(-16,-10,-24,-4,22),(-16,10,-24,4,34)]
for i,(m,s_,tm,ts,f) in enumerate(AR_):
 p=road(m,s_)[0];t_=road(tm,ts)[0];M=lay(p,t_-p,5.);place(still(KR,'KrakenArm_Mesh','Kraken_WalkTheDog',f),M);
 c=M@V((0,-10,2.0)) if 14<f<36 else M@V((0,-3,7));HERO.append((c,3.8 if 14<f<36 else 2.6))
 if 15<=f<=36:
  for k in range(3 if (c-CAM).length>14 else 0):   # the back of the dog is a bus
   B_,h=bone_at(KR,'KrakenArm_Rig','Kraken_WalkTheDog',f,'seat_%d'%(k+1));kid(M@B_@Matrix.Translation(h)@Matrix.Scale(1.05,4),'Surfer_DogRide',1+(f*3+k*4)%14)
  d=(t_-p);d.z=0;d.normalize();n_=V((-d.y,d.x,0))
  for k in range(7):  # and the rest makes way
   w=q.uniform(-1,1);g=c+d*q.uniform(-3.5,5.5)+n_*(1 if k%2 else -1)*q.uniform(1.8,3.6);g=on(g.x,g.y,q.uniform(.8,3.6))
   if (g-CAM).length<13 or (g-CM.translation).length<5:continue
   kid(facing(g,CAM,yaw=q.uniform(-70,70),pitch=q.uniform(-50,40),roll=q.uniform(-60,60)),'Surfer_Blasted' if k%3 else 'Surfer_BassDrop',1+q.randrange(12))
  puffs([on(*(c-d*(1.5+1.1*k)+n_*q.uniform(-.7,.7)).xy,.15) for k in range(4)],.45)
 HOLES+=[(m,s_,2.6),(tm,ts,4.4),((m+tm)/2,(s_+ts)/2,1.6)]
crowd(185,HOLES,HERO,near=9,far=66)
views('kraken',ex=-.32)
