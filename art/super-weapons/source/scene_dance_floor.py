# The bass drops. MOMENT=drop: he has just hit the floor. MOMENT=worm: everybody has learned his dance. Run by shot.py
DF=ROOT_+'/dance-floor.blend';MO=os.getenv('MOMENT','worm');SZ=1.3;stretch(int(os.getenv('RD','3')),int(os.getenv('I0','450')),back=11.0,side=3.2,up=7.0,look=(14,1.0,3.4))
place(still(DF,'DJBooth_Mesh','DJBooth_Drop' if MO=='drop' else 'DJBooth_Groove',12),CM@Matrix.Translation((-.80,.13,2.0))@Matrix.Rotation(pi,4,'Z'));place(still(DF,'DJBooth_RoofArms'),CM@Matrix.Translation((-.80,.13,2.0))@Matrix.Rotation(pi,4,'Z'))
q=random.Random(6);BM,BS=(16.5,-1.6) if MO=='drop' else (19.5,-2.4);bp=road(BM,BS)[0];f=28 if MO=='drop' else 60;HERO=[(bp+Z*(4.4 if MO=='drop' else 2.2),4.2)];yaw=-58
place(still(DF,'MegaBass_Mesh','Bass_Drop',f),facing(bp,CAM,yaw=yaw)@Matrix.Scale(SZ,4));sp=road(30,11.5)[0]+Z*14.5;place(still(DF,'DiscoStar_Mesh','Star_Party',f),facing(sp,CAM,yaw=-8))
# the floor: every other tile, on a grid round the car, tilted with the ground. A wave runs outwards from the fish
c0=on(*j.xy);gx=V((-d2.x,-d2.y,0)).normalized();gy=V((-gx.y,gx.x,0));T_=2.75
for a in range(-9,10):
 for b_ in range(-9,10):
  if (a+b_)%2 or math.hypot(a,b_)*T_>22.5:continue
  p=c0+gx*a*T_+gy*b_*T_;h=height(p.x,p.y);e=1.2;nx=V((gx.x*e,gx.y*e,height(*(p+gx*e).xy)-h)).normalized();ny=V((gy.x*e,gy.y*e,height(*(p+gy*e).xy)-h)).normalized();nz=nx.cross(ny).normalized();r_=(V((p.x,p.y,0))-V((bp.x,bp.y,0))).length;up_=(.34*math.exp(-((r_-11)/2.6)**2) if MO=='drop' else 0)
  place(still(DF,'DanceTile_%d'%(1+(a*2+b_*3)%5)),Matrix.Translation(V((p.x,p.y,h-.03+up_)))@Matrix((nx,nz.cross(nx),nz)).transposed().to_4x4())
if MO=='drop':
 for i in range(34):
  w=q.uniform(0,tau);r_=q.uniform(8.6,13.5);p=on(bp.x+cos(w)*r_,bp.y+sin(w)*r_);g=p+Z*(1.6+4.6*max(0,1-abs(r_-10.5)/5)*q.uniform(.6,1.15))
  if hides(g,HERO,-.4):continue
  kid(facing(g,CAM,yaw=q.uniform(-30,30),roll=q.uniform(-16,16)),'Surfer_BassDrop',1+q.randrange(24))
 pose=lambda p,m,s:('Surfer_Dance_Point',7,math.atan2(CAM.y-p.y,CAM.x-p.x)+pi/2);crowd(150,[(BM,BS,13)],HERO,near=8,far=60,pose=pose)
else:
 fw=facing(bp,CAM,yaw=yaw).to_euler().z
 def pose(p,m,s):return ('Surfer_Worm',1+int((f*1.0+7))%24,fw)
 pose.room=1.0;crowd(150,[(BM,BS,6.4)],HERO,near=6.2,far=52,width=7.8,pose=pose)
puffs([on(bp.x+6.4*cos(w),bp.y+6.4*sin(w),.1) for w in np.linspace(0,tau,13)[:-1]],.5) if MO=='drop' else None
views('dance-floor' if MO=='worm' else 'dance-floor-drop',ex=-.32)
