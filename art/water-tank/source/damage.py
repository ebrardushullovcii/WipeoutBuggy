# ---------- cracks, leaks, puddles and desperate repairs
def cyl(a0,z0,s,h,R):return P(a0+degrees(s/R),R,z0+h)
def crack(a0,z0,size,q,hole=.4,arms=7,rings=2):
 # star fracture drawn as raised white ribbons with a dark core, wrapped on the glass
 def rib_(pts,ws,R,m):
  b=len(vs)
  for i,p in enumerate(pts):
   t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized();n=V((-t.y,t.x));w=ws[i]/2
   for k in(-1,1):c=p+n*k*w;vs.append(cyl(a0,z0,c.x,max(G0-z0+.05,min(G1-z0-.4,c.y)),R))
  for i in range(len(pts)-1):face([b+2*i+1,b+2*i,b+2*i+2,b+2*i+3],m,[(0,0),(1,0),(1,1),(0,1)],False)
 spokes=[]
 def branch(p,ang,L,w,depth):
  pts=[p];n=max(3,int(L/.75));step=L/n
  for i in range(n):
   ang+=q.uniform(-.55,.55);pts.append(pts[-1]+V((cos(ang),sin(ang)))*step)
   if depth<2 and i>0 and q.random()<.34:branch(pts[-1],ang+q.choice([-1,1])*q.uniform(.6,1.1),L*q.uniform(.25,.5),w*.6,depth+1)
  ws=[w*(1-i/(len(pts)-1))**.8+.02 for i in range(len(pts))]
  
  if depth==0:rib_(pts,[k*1.9+.05 for k in ws],RG+.05,deep)
  rib_(pts,ws,RG+.075,foam);return pts
 for i in range(arms):
  a=tau*(i+q.uniform(-.25,.25))/arms;spokes.append(branch(V((cos(a),sin(a)))*hole*.8,a,size*q.uniform(.65,1.15),.2+.045*size,0))
 for k in range(1,rings+1):
  for i in range(arms):
   A,B=spokes[i],spokes[(i+1)%arms];j=k+1
   if j<len(A) and j<len(B) and q.random()<.8:
    m=(A[j]+B[j])/2*.9;rib_([A[j],m,B[j]],[.16,.12,.16],RG+.05,deep);rib_([A[j],m,B[j]],[.09,.06,.09],RG+.075,foam)
 if hole:
  for r,R,m in((hole*1.55,RG+.09,foam),(hole*1.12,RG+.11,blue)):
   N=11;b=len(vs)
   for i in range(N):t=tau*i/N;k=r*(1 if i%2 else .74);vs.append(cyl(a0,z0,k*cos(t),k*sin(t),R))
   face(list(range(b,b+N)),m,None,False)
def splat(p,r,q,m=foam,n=26,z=.05):
 b=len(vs);ph=q.uniform(0,6)
 vs.append(V((p.x,p.y,z)))
 for i in range(n):t=tau*i/n;k=r*(1+.16*sin(t*3+ph)+.09*sin(t*7+ph*2));vs.append(V((p.x+k*cos(t),p.y+k*sin(t),z)))
 for i in range(n):face([b,b+1+i,b+1+(i+1)%n],m,[(.5,.5),(.5+.45*cos(tau*i/n),.5+.45*sin(tau*i/n)),(.5+.45*cos(tau*(i+1)/n),.5+.45*sin(tau*(i+1)/n))],False)
def jet(a,z,reach,r,q,z1=.05,R=RG,swing=0):
 # ballistic spout: thick core, twisted strands, crown splash
 d=rd(a);u=tn(a);o=d*R+Z*z;H=z-z1
 def pos(t):return o+d*reach*t+u*swing*t*t+Z*(-H*(.10*t+.90*t*t))
 K=10
 sweep([pos(i/K) for i in range(K+1)],[r*(.72+.5*(i/K)) for i in range(K+1)],wjet,8,cap=False)
 for j in range(3):
  ph=tau*j/3+q.random();c=[]
  for i in range(K+1):
   t=i/K;dr=(pos(min(1,t+.02))-pos(max(0,t-.02))).normalized();n=dr.cross(u).normalized();c.append(pos(t)+(u*cos(ph+t*4)+n*sin(ph+t*4))*r*(.72+.5*t)*.92)
  sweep(c,[r*(.2+.16*sin(i*1.3+j)) for i in range(K+1)],foam if j%2 else wjet,5)
 e=pos(1);splat(e,r*6.2,q,wsurf,z=.035);ring(V((e.x,e.y,z1)),Z,r*5.2,r*.24,foam,18,4)
 for j in range(7):
  t=tau*j/7+q.uniform(-.2,.2);dd=V((cos(t),sin(t),0));L=r*q.uniform(2.6,4.6);h=r*q.uniform(2.2,5)
  sweep([e+dd*L*k/5+Z*(h*(k/5)*(1.9-1.75*k/5)) for k in range(6)],[r*.42*(1-k/5)**.7+.02 for k in range(6)],foam if j%3==0 else wjet,4)
 for j in range(7):
  t=q.uniform(0,tau);k=q.uniform(.6,4.6)*r;blob(V((e.x+cos(t)*k,e.y+sin(t)*k,z1+q.uniform(.1,4.4)*r)),r*q.uniform(.12,.42),foam)
 for j in range(4):
  t=q.uniform(.12,.95);blob(pos(t)+u*q.uniform(-1.6,1.6)*r+Z*q.uniform(.4,1.6)*r,r*q.uniform(.12,.3),foam)
q=random.Random(12)
C1=[(52,14.4,4.0,.5),(141,14.6,3.6,.5),(-52,14.0,3.6,.45),(-163,17.6,3.2,.42)]
start()
for a,z,s,h in C1:crack(a,z,s,q,h)
c12=finish('HT_S12_Cracks_Small',Z*G0,base)
start();q=random.Random(4)
C2=[(-76,16.4,5.6,.75),(7,12.35,3.2,.0),(103,17.9,5.0,.7),(-150,13.4,4.4,.7),(-116,14.2,5.2,.8),(72,17.6,4.6,.6),(-20,20.3,2.6,0),(22,20.4,2.5,0)]
for a,z,s,h in C2:crack(a,z,s,q,h,8,2)
c2=finish('HT_S2_Cracks_Large',Z*G0,base)
LEAKS=[]
def leak(tag,i,a,z,reach,r,swing=0,**k):
 start();jet(a,z,reach,r,random.Random(i+7),swing=swing,**k);o=finish(f'HT_{tag}_Leak_{i:02d}',P(a,RG,z),base);LEAKS.append(o);return o
leak('S12',1,52,14.4,9.4,.38);leak('S12',2,141,14.6,8.6,.36);leak('S12',3,-52,14.0,8.6,.34)
leak('S2',4,-76,16.4,9.4,.62,-1);leak('S2',5,103,17.9,11.5,.56,2);leak('S2',6,-150,13.4,8.6,.55);leak('S2',7,-116,14.2,9.2,.62);leak('S2',8,72,17.6,11,.5)
# lens tears, thrown clear of the garage mouth
start()
for s in(-1,1):
 e=EY[0 if s<0 else 1];C,n,U=e[1],e[2],e[3]
 for k in(0,1):
  a=C+U*s*(1.35+k*.95)+Z*(-2.42+k*.42)+n*.5;pts=[a+U*s*(3.0+k*1.6)*t+n*(2.6+k*.6)*t+Z*(.9*t-6.6*t*t)*(1.0-.12*k) for t in[i/12 for i in range(13)]]
  sweep(pts,[.2*(1+.25*sin(i*1.7))*(1-.55*i/12) for i in range(13)],wjet,6);sweep([p+V((.05,-.12,.08)) for p in pts],[.07]*13,foam,4)
  for i in range(4):blob(pts[-1]+V((rnd(-.4,.4),rnd(-.4,.4),-.35-i*.5)),.17-.025*i,foam)
fin=finish('HT_S2_Tears',GO,gog)
# crack across the left lens
start();e=EY[0];q=random.Random(2)
def lens(p,R):return onsph(e,p.x,p.y,R)
for a in(.2,1.25,2.3,3.3,4.2,5.3):
 p=V((-.75,.95));pts=[p]
 for i in range(6):
  a+=q.uniform(-.4,.4);p=p+V((cos(a),sin(a)))*.42
  if p.length>2.42:break
  pts.append(p)
 for w,R,m in((.2,RS+.2,deep),(.1,RS+.22,foam)):
  b=len(vs)
  for i,p in enumerate(pts):
   t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized() if len(pts)>1 else V((1,0));n=V((-t.y,t.x));k=w*(1-i/(len(pts)+.5))/1.2
   vs.extend([lens(p-n*k,R),lens(p+n*k,R)])
  for i in range(len(pts)-1):face([b+2*i+1,b+2*i,b+2*i+2,b+2*i+3],m,None,False)
lc=finish('HT_S2_Lens_Crack',GO,gog)
# repairs: planks, tape, plasters, a plunger
start();q=random.Random(8)
def plank(a,z,L,w,rot,m=pine):
 d=rd(a);u=tn(a);p=d*(RG+.5)+Z*z;c,s=cos(radians(rot)),sin(radians(rot));U,W=u*c+Z*s,Z*c-u*s;box(p,(L,w,.2),m,.05,(U,W,d))
 for k in(-1,1):
  for j in(-1,1):bolt(p+U*k*(L/2-.28)+W*j*w*.24+d*.1,d,.09,blue)
plank(-66,18.7,4.4,.8,24);plank(-79,18.0,4.6,.8,-19);plank(-73,16.6,4.2,.75,8)
plank(134,15.9,4.4,.8,-28);plank(146,15.6,4.3,.8,17)
def plaster(p,d,w,h,rot):sticker(p,d,w,h,bandaid,rot=rot)
def curved(a,z,L,w,rot,m,R):
 b=len(vs);c,s=cos(radians(rot)),sin(radians(rot));N=10
 for i in range(N+1):
  for j in(-1,1):x=(i/N-.5)*L;y=j*w/2;vs.append(cyl(a,z,x*c-y*s,x*s+y*c,R))
 for i in range(N):face([b+2*i,b+2*i+2,b+2*i+3,b+2*i+1],m,[(0,i/N),(0,(i+1)/N),(1,(i+1)/N),(1,i/N)][::-1] if 0 else [(i/N,0),((i+1)/N,0),((i+1)/N,1),(i/N,1)],True)
curved(-163,17.6,4.6,1.5,38,bandaid,RG+.14);curved(-163,17.6,4.6,1.5,-38,bandaid,RG+.17)
curved(38,13.0,3.6,1.2,-32,bandaid,RG+.14)
# plaster on the lifebuoy
for a,m in((-28,0),):
 b=len(vs)
 for i in range(9):
  t=radians(150-150*i/8)
  for j in(-1,1):vs.append(P(a+j*3.9,11.0+1.6*cos(t),23.1+1.6*sin(t)))
 for i in range(8):face([b+2*i,b+2*i+1,b+2*i+3,b+2*i+2][::-1],bandaid,[(i/8,0),(i/8,1),((i+1)/8,1),((i+1)/8,0)][::-1])
rep=finish('HT_S12_Repairs',Z*G0,base)
# dents and grime on the lower storey: bashed panels, boards, a stuck surfboard
start()
def dent(a,z,r,q):
 d=rd(a);u=tn(a);N=9;b=len(vs)
 for rr,o,mm in((r*1.25,.17,steel),(r,.19,rub)):
  b=len(vs)
  for i in range(N):t=tau*i/N;k=rr*(1 if i%2 else .68)*q.uniform(.85,1.1);vs.append(P(a+degrees(k*cos(t)/11.4),11.28+o,z+k*sin(t)*.9))
  face(list(range(b,b+N)),mm,None,False)
 for i in range(5):
  t=tau*i/5+q.random();v=u*cos(t)+Z*sin(t);p=d*11.45+Z*z+v*r*.9;w=d.cross(v);b=len(vs);vs.extend([p-w*.3,p+w*.3,p+v*.5+d*.5]);face([b,b+1,b+2],aqua,None,False);face([b+2,b+1,b],steel,None,False)
for a,z,r in((62,2.9,.8),(80,3.9,.95),(-39.5,3.6,.8),(-66,4.9,1.0),(-88,3.3,.8),(118,2.9,.9),(139,3.7,1.0),(-138,3.0,.8),(-113,5.0,1.0)):dent(a,z,r,q)
def board(a,z,ln,m0,m1,tilt,roll):
 d=rd(a);u=tn(a);ax=(d*cos(radians(tilt))+Z*sin(radians(tilt))).normalized();sd=(u*cos(radians(roll))+Z.cross(u)*0).normalized();up=ax.cross(sd).normalized();o=d*11.0+Z*z;rows=[]
 for i in range(13):
  t=i/12;w=.62*sin(pi*(.06+.9*t))**.6;h=.09;c=o+ax*ln*t+up*.35*(t-.5)**2;rows.append([c+sd*w*cos(tau*j/10)+up*h*sin(tau*j/10) for j in range(10)])
 join(rows,m0,10,True,True,False,lambda i,j:m1 if j in(5,7) else m0)
 for k in(-1,0,1):slab(o+ax*ln*.86+sd*k*.3-up*.05,ax,-up,sd,[(-.25,0),(.2,0),(.32,.42),(.12,.4)],.05,red)
board(-57,6.6,3.5,mint,ivory,22,0);board(66,8.2,3.3,yellow,red,-14,0);board(125,6.9,3.4,ivory,aqua,12,0);board(-118,7.9,3.4,orange,ivory,-8,0)
scar=finish('HT_S23_Scars',O,base)
start();q=random.Random(6)
for a,r,rr in((58,18,3.6),(75,16.5,3.2),(-60,19,3.9),(-80,17,3.4),(120,17.5,3.8),(150,19,3.4),(-125,18,3.8),(-155,18.5,3.4)):splat(P(a,r,0),rr,q,wsurf,30,.025);
pud=finish('HT_S2_Puddles',O,base)
