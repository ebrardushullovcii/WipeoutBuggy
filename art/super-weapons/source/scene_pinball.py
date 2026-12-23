# Pinball going off on road 2, seen from the driving camera and from the building view. Run by shot.py
PB=ROOT_+'/pinball.blend';WP=AR+'/weapons-and-items/weapons.blend'
TK=lambda n:print('OUT t',n,'%.1f'%(time.time()-T0),flush=True);TK('open')
I0=300;j,a2,d2,n2=at(2,I0,0);prune(j-d2*25,75);TK('prune')
def road(m,side):   # m metres ahead of the car, side metres to the right of the driver
 i=int(max(5,I0-m*2));p,a,d,n=at(2,i,0);w=p-n*side;return on(w.x,w.y),a
CAM=on(*(j+d2*9.4-n2*-3.0).xy,5.6);TGT=on(*road(13,2.2)[0].xy,1.8)
car=buggy(j+Z*.02,face_(a2+pi)-.05);bpy.context.view_layer.update();CM=car.matrix_world.copy();TK('car')
place(still(PB,'PinballMachine_Mesh','Machine_Fire',10),CM@Matrix.Translation((0,.30,2.18)))
B1=lambda m,s,h,clip,f,**k:(lambda p:place(still(PB,'Boing_Mesh',clip,f),facing(p,CAM,**k)))(road(m,s)[0]+Z*(2+h))
HITS=[]   # (ahead, side)
balls=[(14,-6.0,3.6,'Boing_Bounce',8,dict(yaw=10,pitch=6,roll=8)),(12.5,1.2,0,'Boing_Bounce',1,dict(yaw=-6,pitch=-12)),(29,1.5,5.2,'Boing_Bounce',13,dict(yaw=-10,pitch=8,roll=-14))]
for m,s_,h,c,f,k in balls:B1(m,s_,h,c,f,**k);HITS.append((m,s_))
boards=[(13.5,8.2,3.0,14),(27,-9.0,4.2,-22)]
for m,s_,h,r_ in boards:p=road(m,s_)[0]+Z*h;place(still(PB,'Bonk_Mesh','Bonk_Bounce',8),deck(p,CAM,r_,.12));HITS.append((m,s_))
HERO=[(road(m,s_)[0]+Z*(2+h),2.7) for m,s_,h,*_ in balls]+[(road(m,s_)[0]+Z*h,2.5) for m,s_,h,_ in boards]
def hides(p):
 # stands in front of a face
 for h,r_ in HERO:
  u,w=p-CAM,h-CAM
  if u.length<w.length+1.5 and u.normalized().angle(w.normalized())<(r_*.92+.5)/w.length:return True
 return False
TK('heroes')
# crowd, thinned out where something has just landed
q=random.Random(4);pl=[(0,0,3.6)]+[(m,s_,2.3) for m,s_ in HITS];n_=0
for i in range(6000):
 m=6+54*q.random()**.8;s_=q.uniform(-1,1)*(6.4+.07*m);big=q.random()<.05;r_=1.3 if big else .62
 if n_>=185:break
 if any(math.hypot(m-a,s_-b)<r_+c for a,b,c in pl):continue
 p,an=road(m,s_)
 if hides(p+Z*1):continue
 pl.append((m,s_,r_));surfer(p,face_(an)+q.uniform(-.3,.3),big,q.choice((1,5,10,15,19)));n_+=1
TK('crowd %d'%n_)
# stuffed surfers bouncing about
KF=[('BallKid_Bounce',f) for f in(1,4,8,12)];nk=0;KP=[]
for (m,s_) in HITS+[(35,3),(21,3),(22,-4),(40,-4)]:
 for i in range(9):
  a=q.uniform(0,tau);r_=q.uniform(2.6,7.5);mm,ss=m+r_*cos(a),s_+r_*sin(a)
  if mm<8 or abs(ss)>13:continue
  h=max(0,q.uniform(-.8,3.4));p=road(mm,ss)[0]+Z*h
  if hides(p+Z*.9) or (mm<12 and abs(ss)<3) or any((p-k).length<1.7 for k in KP):continue
  KP.append(p);t_=1 if h>0 else 0;place(still(PB,'BallKid_Mesh',*q.choice(KF)),facing(p,CAM,yaw=q.uniform(-55,55),pitch=t_*q.uniform(-40,30),roll=t_*q.uniform(-60,60)));nk+=1
for m,s_,h,f,yw,pt,rl in((9.5,-3.6,2.0,8,22,-8,-24),(9.2,5.6,1.5,12,-20,6,28),(17,-10.5,3.6,4,20,10,40)):place(still(PB,'BallKid_Mesh','BallKid_Bounce',f),facing(road(m,s_)[0]+Z*h,CAM,yaw=yw,pitch=pt,roll=rl))
TK('stuffed %d'%(nk+3))
# staging only: swooshes, stars, dust
CO=[mat('sw%d'%i,c,.4,.35) for i,c in enumerate(('fff4d8','ffc21c','ff6a4a'))]
def swoosh(p0,p1,h,r):
 m=Mesh();p0,p1=V(p0),V(p1);u=(p1-p0).cross(Z).normalized();pt=lambda t:p0.lerp(p1,t)+Z*4*h*t*(1-t)
 for k,(o,c) in enumerate(((0,1),(.5,2),(-.5,0))):m.tube([pt(t)+u*o*r+Z*abs(o)*r*-.3 for t in np.linspace(.12,.80 if k==0 else .7,16)],[.015+r*.10*e for e in np.linspace(0,1,16)],CO[c],7)
 show(m,'swoosh')
horn=CM@V((0,-.7,2.8))
swoosh(road(19,-13)[0]+Z*1.0,road(14.6,-6.6)[0]+Z*5.2,1.6,1);swoosh(road(36,-7)[0]+Z*.5,road(30,1.2)[0]+Z*7.0,2.6,1.1);swoosh(road(20,14)[0]+Z*.5,road(14,8.6)[0]+Z*3.6,1.4,.8)
for m,s_ in HITS[:3]:puffs([road(m+2.4*cos(t),s_+2.4*sin(t))[0] for t in np.linspace(0,tau,9)[:-1]],.42)
stars(road(12.5,1.2)[0]+Z*2.6,3.3,8,.42);stars(road(29,1.5)[0]+Z*1.5,2.6,5,.4)
hi=on(*(j-d2*13).xy,0)
CAMS={'pinball':('pinball',CAM,TGT,26,-.35),'above':('pinball-from-above',hi+Z*38+d2*24,hi,30,-.35)}
TK('staging')
w=SC.split('-')[1] if '-' in SC else 'pinball';shots(list(CAMS.values()) if w=='all' else [CAMS[w]])
