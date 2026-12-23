# Tsunami going off on road 2, from the driving camera and from the building view. Run by shot.py
TS=ROOT_+'/tsunami.blend';WP=AR+'/weapons-and-items/weapons.blend'
I0=300;j,a2,d2,n2=at(2,I0,0);prune(j-d2*20,75);c0=on(*j.xy);fw=math.atan2(-d2.y,-d2.x)
def polar_(r,a):p=c0+V((cos(a),sin(a),0))*r;return on(p.x,p.y)
def seg(r,i,n0=0):
 # one Flo, upright on the ground at distance r and scaled so ten of them close the ring. Returns the height of both ends too
 a=fw+tau*i/10+n0;k=r/30;p=polar_(r,a);o=V((cos(a),sin(a),0));x=V((o.y,-o.x,0));M=Matrix.Translation(p)@Matrix((x,o,Z)).transposed().to_4x4()@Matrix.Scale(k,4)
 return M,a,[(polar_(r,a+s_*pi/10).z-p.z)/k for s_ in(-1,1)]    # +X is clockwise, so end_L is at the smaller angle
def bend(co,E):t=max(-1,min(1,math.atan2(co.x,co.y+30)/(pi/10)));return abs(t)*(E[0] if t>0 else E[1])
R1=19.;R2=4.7;RID=[];lib(TS)
SPT=[lib(TS)['RideSpot_%d'%q].location.copy() for q in(1,2,3,4)]
for ring,(r,n0) in enumerate(((R1,.0),(R2,.12))):
 for i in range(10):
  M,a,E=seg(r,i,n0);d=min(i,10-i);f=1+int((11+(i if i<=5 else i-10)*2.4))%24;w=still(TS,'FloWave_Water','Flo_StadiumWave',f).copy()
  for v in w.vertices:v.co.z+=bend(v.co,E)      # what the bones end_L and end_R do
  place(w,M);place(still(TS,'FloWave_Flo','Flo_StadiumWave',f),M)
  if ring==0:
   for q in(0,1,2,3) if d<2 else (0,3) if d<4 else ():RID.append((M@(SPT[q]+Z*bend(SPT[q],E)),a,f))
CAM=on(*(j+d2*10.8+n2*2.6).xy,6.6);TGT=on(*(j-d2*11-n2*1.4).xy,2.0)
car=buggy(j+Z*.02,face_(a2+pi)-.05);bpy.context.view_layer.update();CM=car.matrix_world.copy();place(still(TS,'TsunamiFlippers_Mesh','Flippers_Wave',13),CM)
q=random.Random(6)
for p,a,f in RID:place(still(TS,'WaveKid_Mesh','WaveKid_Ride',1+(f+q.randrange(-2,3)-1)%24),facing(p,c0,yaw=q.uniform(-18,18),roll=q.uniform(-10,10)))
# crowd: nobody left inside the ring, a crush just outside it
pl=[];n_=0
def road(m,side):
 i=int(max(5,I0-m*2));p,a,d,n=at(2,i,0);w=p-n*side;return on(w.x,w.y),a
for i in range(9000):
 if n_>=175:break
 m_=20+44*q.random()**1.1;p,an=road(m_,q.uniform(-1,1)*(8.6+.05*m_));big=q.random()<.05;rr=1.3 if big else .60
 if (p.xy-c0.xy).length<R1+3.4 or any((p.xy-b.xy).length<rr+c for b,c in pl):continue
 pl.append((p,rr));surfer(p,face_(an)+q.uniform(-.3,.3),big,q.choice((1,5,10,15,19)));n_+=1
# thrown over the top
for i in range(13):
 a=fw+(i-6)*.10+q.uniform(-.03,.03);p=polar_(R1+q.uniform(1,4),a)+Z*q.uniform(4.6,7.2);place(still(TS,'WaveKid_Mesh','WaveKid_Ride',q.choice((6,9,12,18))),facing(p,CAM,yaw=q.uniform(-60,60),pitch=q.uniform(-70,40),roll=q.uniform(-80,80)))
print('OUT crowd',n_,'riders',len(RID),flush=True)
# staging only: foam lines left on the ground, spray off the crest
for r,w_ in((8.6,.06),(12.6,.10)):
 for b0 in range(7):
  a0=tau*b0/7+r;m=Mesh();m.tube([polar_(r+.30*sin(9*a+r),a)+Z*.03 for a in np.linspace(a0,a0+.52,14)],[.01+w_*sin(pi*e) for e in np.linspace(0,1,14)],FOAM,6);show(m,'foam line')
m=Mesh()
for i in range(230):a=fw+q.uniform(-1.9,1.9);p=polar_(R1+q.uniform(-.6,2.6),a)+Z*q.uniform(1.6,4.4);rr=q.uniform(.05,.20);m.ball(p,rr,W[q.randrange(3,6)],7,4)
show(m,'spray')
hi=c0-d2*3
CAMS={'tsunami':('tsunami',CAM,TGT,24,-.3),'above':('tsunami-from-above',hi+Z*58+d2*30,hi,30,-.35)}
w=SC.split('-')[1] if '-' in SC else 'tsunami';shots(list(CAMS.values()) if w=='all' else [CAMS[w]])
