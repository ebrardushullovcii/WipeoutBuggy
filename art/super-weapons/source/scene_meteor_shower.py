# Five coconuts on five crowds on road 4. Two are coming down, one has just hit, two are being served. Run by shot.py
MS=ROOT_+'/meteor-shower.blend';stretch(int(os.getenv('RD','4')),int(os.getenv('I0','300')),look=(15,1.6,3.2),up=6.0)
place(still(MS,'RexMortar_Mesh','RexMortar_Fire',5),CM@Matrix.Translation((1.02,1.04,1.31)));q=random.Random(8);HERO=[];HOLES=[]
def coco(m,s_,z,clip,f,yaw=0,pitch=0,roll=0):
 p=road(m,s_)[0];place(still(MS,'CocoMeteor_Mesh',clip,f),facing(p+Z*z,CAM,yaw=yaw,pitch=pitch,roll=roll));HERO.append((p+Z*(z+1.6),2.5 if z else 3.5));z==0 and HOLES.append((m,s_,4.3))
 if z:   # the way it came, as a streak
  t_=Mesh();d=V((-.25*(1 if s_>0 else -1),.1,1)).normalized();q0=p+Z*(z+3.2)
  sd=d.cross(Y).normalized();u_=sd.cross(d)
  for n_ in range(9):
   an=n_*2.4;o=(sd*cos(an)+u_*sin(an))*(.5+.42*(n_%4));l=5.5+2.6*((n_*5)%4);b0=.6*(n_%3);t_.tube([q0+o+d*(b0+l*e) for e in np.linspace(0,1,7)],[.13*sin(pi*(.12+.88*e)) for e in np.linspace(0,1,7)],CO[n_%3],6)
  show(t_,'streak')
CO=[mat('st%d'%i,c,.5,.6) for i,c in enumerate(('fff0b0','ff9a1e','ff5a14'))]
coco(13.8,-4.2,0,'Coco_Land',34,10);coco(19,6.0,0,'Coco_Land',7,-10);coco(36,-1.0,0,'Coco_Land',40,0);coco(25,-9.5,8.4,'Coco_Fall',2,14,-8,-8);coco(32,7.0,10.0,'Coco_Fall',9,-10,-8,10)
for m,s_,n,r0,h1 in((19,6.0,14,3.6,5.8),(13.8,-4.2,4,5.6,2.6),(36,-1.0,7,4.8,3.6)):
 for i in range(n):
  a=tau*i/n+q.uniform(-.25,.25);r_=r0*q.uniform(.9,1.7);p=road(m+r_*cos(a)*.8,s_+r_*sin(a))[0]+Z*q.uniform(1.6,h1)
  if hides(p,HERO,-.6):continue
  kid(facing(p,CAM,yaw=q.uniform(-100,100),roll=q.uniform(-30,30)),'Surfer_Blasted',1+q.randrange(12))
crowd(190,HOLES,HERO[:3],near=8,far=64)
puffs([road(19+4.4*cos(t),6+4.4*sin(t))[0] for t in np.linspace(0,tau,12)[:-1]],.42)
views('meteor-shower')
