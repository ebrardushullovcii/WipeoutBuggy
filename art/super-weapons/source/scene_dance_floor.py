# The bass drops. MOMENT=drop: he has just hit the record. MOMENT=worm: everybody flops with him. MOMENT=spin: everybody stands on his head. Run by shot.py
DF=ROOT_+'/dance-floor.blend';BD=ROOT_+'/breaker-dance.blend';MO=os.getenv('MOMENT','spin');SZ=1.3;stretch(int(os.getenv('RD','3')),int(os.getenv('I0','450')),back=11.0,side=3.2,up=7.0,look=(14,1.0,6.2));S.cycles.transparent_max_bounces=16
f={'drop':24,'worm':39,'spin':int(os.getenv('F','76'))}[MO];BM_=CM@Matrix.Translation((-.80,.13,2.0))@Matrix.Rotation(pi,4,'Z')
place(still(DF,'DJBooth_Mesh','DJBooth_Drop' if MO=='drop' else 'DJBooth_Groove',12),BM_);place(still(DF,'DJBooth_RoofArms'),BM_)
# the fish, and the armadillo above the same spot at the same scale. He turns with the fish, so his place beside him is always the same one
q=random.Random(6);BM,BS=19.5,-1.6;bp=road(BM,BS)[0];HERO=[(bp+Z*2.4,4.2)] if MO!='spin' else [(bp+Z*3.4,3.4)];yaw={'drop':-58,'worm':-58,'spin':float(os.getenv('YAW','90'))}[MO];FM=facing(bp,CAM,yaw=yaw)@Matrix.Scale(SZ,4);place(still(DF,'MegaBass_Mesh','Bass_Drop',f),FM)
SM=facing(bp+Z*11.5*SZ,CAM,yaw=yaw if MO=='spin' else -20)@Matrix.Scale(SZ,4);[place(still(DF,n,'Star_Party',f),SM) for n in('DiscoStar_Mesh','DiscoStar_Beams')]
# the floor: every other tile, on a grid round the car, tilted with the ground. A ring of light runs outwards from the fish on every beat
c0=on(*j.xy);gx=V((-d2.x,-d2.y,0)).normalized();gy=V((-gx.y,gx.x,0));T_=2.75;WAVE={'drop':12,'worm':17,'spin':13.5}[MO]
for a in range(-11,12):
 for b_ in range(-11,12):
  if (a+b_)%2 or math.hypot(a,b_)*T_>28:continue
  p=c0+gx*a*T_+gy*b_*T_;r_=(V((p.x,p.y,0))-V((bp.x,bp.y,0))).length
  if r_<9.6:continue          # the record lies here
  h=height(p.x,p.y);e=1.2;nx=V((gx.x*e,gx.y*e,height(*(p+gx*e).xy)-h)).normalized();ny=V((gy.x*e,gy.y*e,height(*(p+gy*e).xy)-h)).normalized();nz=nx.cross(ny).normalized();c_=1+(a*2+b_*3)%5
  M_=Matrix.Translation(V((p.x,p.y,h-.03)))@Matrix((nx,nz.cross(nx),nz)).transposed().to_4x4();place(still(DF,'DanceTile_%d'%c_),M_);w=1.8*math.exp(-((r_-WAVE)/2.3)**2)
  if w>.3 and (V((p.x,p.y,h))-CAM).length>13:place(still(DF,'DanceShaft_%d'%c_),M_@Matrix.Translation((0,0,.12))@Matrix.Diagonal((1,1,w,1)))
CL='Surfer_Headspin' if MO=='spin' else 'Surfer_Copycat'
# two tower breakers have learned it too
for m,s_,k in((11.6,5.2,1),(25,7.5,5)):
 p=road(m,s_)[0];place(still(BD,'Knuckles','Breaker_'+CL.split('_')[1],k if MO=='spin' else f),Matrix.Translation(p)@Matrix.Rotation(math.atan2(CAM.y-p.y,CAM.x-p.x)+pi/2,4,'Z'))
if MO=='drop':
 for i in range(34):
  w=q.uniform(0,tau);r_=q.uniform(8.8,13.5);p=on(bp.x+cos(w)*r_,bp.y+sin(w)*r_);g=p+Z*(1.6+4.6*max(0,1-abs(r_-10.5)/5)*q.uniform(.6,1.15))
  if hides(g,HERO,-.4):continue
  kid(facing(g,CAM,yaw=q.uniform(-30,30),roll=q.uniform(-16,16)),'Surfer_BassDrop',1+q.randrange(24))
 puffs([on(bp.x+8.8*cos(w),bp.y+8.8*sin(w),.1) for w in np.linspace(0,tau,13)[:-1]],.5)
fw=facing(bp,CAM,yaw=yaw).to_euler().z
# the ones who got the best places, right at the record
if MO!='drop':
 got=[]
 for i in range(900):
  w,r_=q.uniform(0,tau),9.3+6*q.random()**1.4;p=on(bp.x+cos(w)*r_,bp.y+sin(w)*r_)
  if any((p-g).length<1.75 for g in got) or (p-CAM).length<13 or (p-j).length<4.2 or any((p-road(m,s_)[0]).length<2.4 for m,s_ in((11.6,5.2),(25,7.5))):continue
  got.append(p);place(look(deal(p,q),CL,1+q.randrange(12) if MO=='spin' else f,0 if (p-CAM).length<24 else 1,False),Matrix.Translation(p)@Matrix.Rotation(q.uniform(0,tau) if MO=='spin' else fw,4,'Z'))
 print('OUT at the record',len(got))
def pose(p,m,s):return (CL,(1+q.randrange(12)) if MO=='spin' else f,None if MO=='spin' else fw)
pose.room=1.0;skip=lambda p:(V((p.x,p.y,0))-V((bp.x,bp.y,0))).length<(9.4 if MO=='drop' else 16.2);crowd(130,[(11.6,5.2,1.6),(25,7.5,1.6)],HERO,near=6.2,far=56,width=8.6,pose=pose,skip=skip)
views('dance-floor' if MO=='spin' else 'dance-floor-'+MO,lens=20,ex=-.32)
