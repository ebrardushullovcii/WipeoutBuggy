# ---------- glass drum, ribs, collars, lifebuoy rim, side pipes, high board
RIBS=[22.5+45*i for i in range(8)]
start();arcs([(RG,G0),(RG,G1)],22.5,382.5,64,glass,8);gls=finish('HT_S012_Glass',Z*G0,base)
def rib(a,pts,q=1,m=orange):
 # pts: (radius offset, z) path of the rib centre line
 d=rd(a);u=tn(a);rows=[]
 for i,(r,z) in enumerate(pts):
  p,n=pts[max(0,i-1)],pts[min(len(pts)-1,i+1)];w=V((n[0]-p[0],n[1]-p[1])).normalized();c=d*r+Z*z;o=d*w.y-Z*w.x
  rows.append([c+u*x*.29+o*y*.2 for x,y in[(-1,-1),(-.8,.8),(-.55,1),(.55,1),(.8,.8),(1,-1)]][::-1])
 join(rows,m,6,False)
def collar(a0,a1,n):
 arcs([(10.7,21.2),(11.2,21.25),(11.25,21.35),(11.25,21.85),(11.1,21.95)],a0,a1,n,blue,max(1,n//8))
 arcs([(11.1,21.9),(11.35,21.95),(11.35,22.25),(10.4,22.35)],a0,a1,n,gold,max(1,n//8));arcs([(10.35,21.2),(10.35,22.35)],a0,a1,n,blue,max(1,n//8),True,True)
start()
for a in RIBS:
 rib(a,[(RG+.16,11.0),(RG+.16,16),(RG+.16,21.3)])
 for z in(11.7,20.7):box(P(a,RG+.36,z),(.8,.5,.2),blue,.05,(tn(a),Z,rd(a)));[bolt(P(a,RG+.47,z)+tn(a)*k*.27,rd(a),.08,gold) for k in(-1,1)]
collar(0,360,64)
for i in range(32):bolt(P(i*11.25,11.25,21.6),rd(i*11.25),.1,steel)
frm=finish('HT_S012_Vessel_Frame',Z*G0,base)
BUOY=Z*23.1
def buoy(mode):
 start();rows=[];n=72;k=12
 for i in range(n):
  a=i*360/n;r=1.55;R=11.0;dz=0
  if mode==2: # punctured front-right: sags and creases
   s=max(0,1-abs(((a-52+180)%360)-180)/40);s=s*s*(3-2*s);r=1.55*(1-.42*s)*(1+.07*s*sin(a*1.1));dz=-.75*s;R=11-.05*s
  rows.append([P(a,R+r*cos(tau*j/k)*(1.0),23.1+dz+r*sin(tau*j/k)*(1 if mode<2 else 1-.18*(dz<-.1))) for j in range(k)])
 join(rows,red,k,True,False,True,lambda i,j:ivory if (j+3)%18<6 else red)
 # rope looped along the outside
 L=[]
 for i in range(73):
  a=i*360/72;s=max(0,1-abs(((a-52+180)%360)-180)/40) if mode==2 else 0
  L.append(P(a,12.62-.6*s,22.75-.55*abs(sin(radians(a*4)))-1.0*s*s))
 sweep(L[:-1],.09,rope,5,True)
 for i in range(8):
  a=i*45;s=max(0,1-abs(((a-52+180)%360)-180)/40) if mode==2 else 0
  q=P(a,11+.3*s,23.1-.7*s);ring(q,tn(a),1.6*(1-.36*s),.1,rope,16,4)
 return finish('HT_S01_Lifebuoy' if mode<2 else 'HT_S2_Lifebuoy_Flat',BUOY,base)
bu=buoy(0);bu2=buoy(2)
# ---- side pipes: arms akimbo, with a gauge each
PX=15.35
def sidepipe(s,part='all'):
 start();k=mark()
 def q(x,z):return V((x,0,z))
 lo=[q(11.0,3.6),q(PX-1.9,3.6)]+[q(PX-1.9+1.9*sin(t),5.5-1.9*cos(t)) for t in [j*pi/14 for j in range(1,8)]]
 # over the rim and down, like a bath tap; high enough for the goggles to turn underneath
 hi=[q(12.75+2.6*cos(t),23.4+2.6*sin(t)) for t in [j*pi/14 for j in range(0,8)]]+[q(10.4-1.5*sin(t),24.5+1.5*cos(t)) for t in [j*pi/10 for j in range(0,6)]]+[q(8.9,24.15)]
 col=lambda i,j:orange
 if part=='all':sweep(lo+[q(PX,9),q(PX,13),q(PX,18)]+hi,.98,orange,16)
 else: # snapped stump with a flared, torn mouth
  sweep(lo+[q(PX,9),q(PX,11.2),q(PX+.12,12.0)],[.98]*(len(lo)+2)+[1.12],orange,18,cap=False)
  sweep([q(PX+.12,12.0),q(PX+.1,11.6),q(PX,10.6)],[1.08,.9,.88],rub,18)
  for i in range(9):
   t=tau*i/9;d=V((cos(t),sin(t),0));u=V((-sin(t),cos(t),0));c=q(PX+.12,11.95)+d*1.08;b=len(vs);h=.5+.5*(i%3)
   vs.extend([c-u*.36,c+u*.36,c+d*(.35+.2*(i%2))+Z*h]);face([b,b+1,b+2],orange,None,False);face([b+2,b+1,b],rub,None,False)
 def flange(z,x=PX,c=blue):rod(q(x,z-.26),q(x,z+.26),1.2,c,16,.06);rod(q(x,z-.08),q(x,z+.08),1.24,steel,16)
 flange(5.7);flange(10.0)
 for z in(6.3,6.62):rod(q(PX,z-.09),q(PX,z+.09),1.02,ivory,18)
 rod(q(11.2,3.6),q(11.75,3.6),1.4,blue,20,.08);pins(q(11.75,3.6),X,1.18,8,.1,steel)
 # valve facing out
 rod(q(PX,8.2)-Z*.7,q(PX,8.2)+Z*.7,1.14,deep,18,.1);rod(q(PX+.9,8.2),q(PX+1.55,8.2),.36,gold,14,.05);wheel(q(PX+1.6,8.2),X,1.05)
 for z in(9.72,):
  for i in(-1,1):beam(V((13.0,i*.95,z)),V((PX-.2,i*.75,z)),(.26,.3),blue)
 if part=='all':
  flange(18.6);flange(22.8);rod(q(11.35,26),q(11.65,26),1.18,blue,16,.05);rod(q(8.9,24.5),q(8.9,24.2),1.1,ivory,16,.04);lat(q(8.9,24.25),-Z,[(0,1.05),(.1,1.2),(.55,1.32),(.7,1.25),(.7,1.0),(.2,.85)],blue,16,False);sticker(q(8.9,23.85),-Z,1.9,1.9,wsurf,True,16);wheel(q(11.5,27.35),Z,.8);rod(q(11.5,26.9),q(11.5,27.35),.2,gold,8)
  for z in(17.75,18.05):rod(q(PX,z-.09),q(PX,z+.09),1.02,ivory,18)
  c=q(PX,14.0);rod(c-Z*2.0,c-Z*1.7,1.16,blue,18,.05);rod(c+Z*1.7,c+Z*2.0,1.16,blue,18,.05)
  for a,b,r,m in[(-.2,1.3,1.35,steel),(1.1,1.5,2.05,orange),(1.45,1.62,1.8,ivory),(1.55,2.0,1.7,blue),(1.95,2.1,1.52,gold)]:rod(c+X*a,c+X*b,r,m,32,.05)
  pins(c+X*1.5,X,1.92,12,.1,blue);sticker(c+X*2.11,X,2.86,2.86,dial,True,36)
 if s<0:spin(k,180)
 return finish({'all':'HT_S012_Pipe_','stub':'HT_S3_Pipe_Snapped_'}[part]+('Right' if s>0 else 'Left'),O if part=='all' else O,base)
pr=sidepipe(1);pl=sidepipe(-1)
start()
pl3=pl.copy();pl3.name='HT_S3_Pipe_Left';S.collection.objects.link(pl3) # same mesh, survives the burst
TRI[pl3.name]=TRI[pl.name]
NEED=[]
for nm,s in(('Right',1),('Left',-1)):
 for tag in(['S012'] if s>0 else ['S0123']):
  start();c=V((s*(PX+2.16),0,14.0));k=mark()
  c2=V((PX+2.16,0,14.0));n=X
  slab(c2,Y,Z,X,[(-.2,-.32),(.2,-.32),(.05,1.12),(-.05,1.12)],.08,red,.015);rod(c2-X*.06,c2+X*.1,.2,blue,12)
  if s<0:spin(k,180)
  o=finish(f'HT_{tag}_Needle_{nm}',c,base);o['Pivot']='Local X. Full %+d deg, empty %+d deg'%(-125*s,125*s);NEED.append((o,s))
# ---- high board behind the rim
start();A=-140;d=rd(A);u=tn(A)
BR=14.75     # stands clear of the turning goggles
for i in(-1,1):
 rod(d*BR+u*i*.75+Z*9.4,d*BR+u*i*.75+Z*26.6,.14,steel,8);rod(d*BR+u*i*.75+Z*22.3,d*11.1+u*i*.75+Z*22.15,.1,blue,8)
 beam(d*12.9+u*i*.75+Z*9.75,d*(BR+.25)+u*i*.75+Z*9.75,(.34,.4),blue,.04);rod(d*12.6+u*i*.75+Z*8.95,d*BR+u*i*.75+Z*9.6,.1,blue,6)
for i in range(41):z=9.9+i*.38;rod(d*BR-u*.75+Z*z,d*BR+u*.75+Z*z,.065,steel if i%4 else orange,6)
box(d*12.05+Z*25.35,(1.7,5.9,.2),aqua,.05,(u,-d,Z),0);box(d*12.05+Z*25.47,(1.3,5.6,.06),ivory,0,(u,-d,Z));box(d*9.15+Z*25.36,(1.76,.7,.26),red,.05,(u,-d,Z))
for i in(-1,1):sweep([d*BR+u*i*.75+Z*26.5,d*(BR-.35)+u*i*.8+Z*26.75,d*11.8+u*i*.8+Z*26.75,d*11.4+u*i*.8+Z*26.4,d*11.4+u*i*.8+Z*25.4],.09,orange,8)
rod(d*11.3-u*.95+Z*25.1,d*11.3+u*.95+Z*25.1,.26,blue,12,.04)
brd=finish('HT_S012_HighBoard',d*BR+Z*9.75,base)
# ---------- the endless wave. Column scales in Z, wave turns in Z, both ride the water level
LV0=19.7;WR=10.42;CZ=11.1
start();arcs([(WR,CZ),(WR,LV0)],0,360,64,wside,4);colm=finish('HT_S012_Water_Column',Z*CZ,base)
PF=[(0,0),(60,.12),(120,.5),(180,1.25),(225,2.25),(258,3.5),(280,4.65),(296,5.25),(309,5.1),(319,4.5),(324,3.75)]     # back, crest, lip
UN=[(324,3.75),(317,4.05),(309,3.95),(302,3.3),(299,2.4),(303,1.4),(314,.6),(332,.15),(360,0)]                          # inside the barrel
pf=catmull(PF,5);un=catmull(UN,4);prof=pf+un[1:]
AMP=1.5
def lim(z):f=max(0,min(1,(z-20.9)/.8));return WR+(9.3-WR)*f*f*(3-2*f)   # tuck in behind the collar and lifebuoy
def wpt(q,t,off=0):
 # q profile point, t 0..1 radius fraction
 k=min(1,t*1.02)**.68;lead=-46*(1-t)**1.2
 z=LV0+q.y*AMP*k*(.93+.07*sin(t*5));return P(q.x+lead,min(WR*t,lim(z)),z)+Z*off
def wave():
 start();T=[.02,.14,.28,.42,.56,.69,.81,.92,1.0];n=len(prof)
 rows=[[wpt(q,t) for q in prof] for t in T]
 b=len(vs)
 for r in rows:vs.extend(r)
 L=[0]
 for a,c in zip(prof,prof[1:]):L.append(L[-1]+hypot((a.x-c.x)*.16,a.y-c.y))
 for j in range(len(T)-1):
  for i in range(n-1):
   A=b+j*n+i;B=A+n;u0=L[i]/L[-1];u1=L[i+1]/L[-1]
   face([A,B,B+1,A+1],wsurf,[(u0,T[j]),(u0,T[j+1]),(u1,T[j+1]),(u1,T[j])])
 # side seen through the glass
 z0=-1.2
 def col(a,lo,hi):lo,hi=[LV0+h*(AMP*.9258*1.0 if h>0 else 1) for h in(lo,hi)];return P(a,lim(lo),lo),P(a,lim(hi),hi)
 def strip(S1):
  g=lambda h:LV0+h*(AMP*.9258 if h>0 else 1);K=3
  f=lambda z:max(.02,min(.94,.62+(z-LV0)*.04))
  for (a0,l0,h0),(a1,l1,h1) in zip(S1,S1[1:]):
   u0=(a0%90)/90;u1=min(1,u0+(a1-a0)/90);b=len(vs);zz=[[g(l)+(g(h)-g(l))*k/K for k in range(K+1)] for l,h in((l0,h0),(l1,h1))]
   for a,q_ in((a0,zz[0]),(a1,zz[1])):vs.extend([P(a,lim(z)-.01,z) for z in q_])
   for k in range(K):
    A,B=b+k,b+K+1+k;face([A,B,B+1,A+1],wside,[(u0,f(zz[0][k])),(u1,f(zz[1][k])),(u1,f(zz[1][k+1])),(u0,f(zz[0][k+1]))])
 import bisect
 def at(cur,a):
  for p,q in zip(cur,cur[1:]):
   if (p.x-a)*(q.x-a)<=0 and p.x!=q.x:return p.y+(q.y-p.y)*(a-p.x)/(q.x-p.x)
  return cur[-1].y
 inner=min(un,key=lambda p:p.x);ii=un.index(inner);roof=un[:ii+1];front=un[ii:]
 strip([(p.x,z0,p.y) for p in pf if p.x<inner.x]+[(inner.x,z0,at(pf,inner.x))])
 As=[inner.x+(324-inner.x)*i/8 for i in range(9)];strip([(a,at(roof,a),at(pf,a)) for a in As])
 strip([(p.x,z0,p.y) for p in front])
 # foam: rolled lip, crest cap, splash where it lands
 for w,(m0,rr) in enumerate([(foam,.46),(foam,.28)]):
  pts=[wpt(V((324-w*7,3.75+w*.95)),t) for t in[.1+.9*i/22 for i in range(22)]]
  pts=[p*1 for p in pts];sweep(pts,[max(.05,rr*(.35+.75*i/21)*(1+.32*sin(i*2.1+w))) for i in range(22)],m0,8)
 edge=[wpt(p,1,.05) for p in pf if p.x>236]+[wpt(p,1) for p in roof[-4:-1]]*0;m=len(edge);sweep(edge,[.12+.42*(i/(m-1))**1.3*(1+.18*sin(i*2.2)) for i in range(m)],foam,8)
 for i in range(9):p=edge[m-2-i//2]+V((rnd(-.5,.5),rnd(-.5,.5),rnd(0,.7)));blob(p,rnd(.18,.42),foam)
 q=random.Random(3)
 for i in range(34):
  t=q.uniform(.3,.95);a=324+q.uniform(-3,17);p=wpt(V((a,max(0,.15))),t);r=q.uniform(.16,.5)*(.4+t*.7);blob(p+Z*r*.2,(r,r,r*.7),foam)
 for i in range(16):
  t=q.uniform(.35,.96);p=wpt(V((q.uniform(300,326),q.uniform(5.0,6.0))),t);blob(p,q.uniform(.1,.3),foam)
 # trailing foam streaks up the back
 for t in(.35,.52,.68,.83,.95):
  a0=q.uniform(150,215);pts=[]
  for i in range(16):
   a=a0+(300-a0)*i/15;pts.append(V((a,0)))
  y=[at(pf,p.x) for p in pts];sweep([wpt(V((p.x,h)),t+.018*sin(i*.8),.02) for i,(p,h) in enumerate(zip(pts,y))],[.02+.1*sin(pi*i/15) for i in range(16)],foam,6,squash=.6)
 # rim foam line against the glass
 pts=[wpt(V((q0.x,q0.y)),.985,.03) for q0 in prof if q0.x<296 and q0 in pf][::2];sweep(pts,.09,foam,6)
 return finish('HT_S012_Water_Wave',Z*LV0,base)
wav=wave()
# ---------- the duck. Faces -X in its own frame, tangent to the ride
def duck(name,o,par):
 start();s=1.0;L=lambda x,y,z:V(o)+V((x,y,z))
 rows=[];N=20
 for i in range(13):
  t=i/12;x=-2.0+4.3*t;w=1.75*sin(pi*min(1,t*.96+.03))**.62;h=1.35*sin(pi*min(1,t*.93+.05))**.6;zc=1.05+.5*max(0,t-.6)**1.2*3.2
  if i in(0,12):w=.12;h=.1
  rows.append([L(x,w*cos(tau*j/N),zc+h*sin(tau*j/N)*(1 if sin(tau*j/N)>0 else .8)) for j in range(N)])
 join(rows,yellow,N)
 for k in(-1,1):ball(L(.35,k*1.62,1.45),(1.15,.34,.68),yellow,14,8,(V((.96,0,.28)),Y,V((-.28,0,.96))));ball(L(.95,k*1.7,1.6),(.7,.26,.4),yellow,12,7,(V((.9,0,.44)),Y,V((-.44,0,.9))))
 ball(L(-1.15,0,3.05),(1.28,1.22,1.2),yellow,22,14)
 # bill
 ball(L(-2.45,0,2.86),(.72,.66,.17),orange,16,8,(V((.98,0,-.17)),Y,V((.17,0,.98))));ball(L(-2.32,0,2.62),(.52,.52,.13),orange,14,7,(V((.98,0,.12)),Y,V((-.12,0,.98))))
 # shades: it is that kind of duck
 for k in(-1,1):
  n=V((-.86,k*.5,.05)).normalized();p=L(-1.15,0,3.05)+n*1.2+Z*.32;u=Z.cross(n).normalized();w=n.cross(u)
  slab(p,u,w,n,rect(.98,.7,.26,3),.2,rub,.04,True);slab(p+n*.1,u,w,n,rect(.78,.5,.2,3),.04,duckeye,.0,True)
  rod(p-u*k*-.45,L(-.75,k*1.2,3.42),.07,rub,8)
 rod(L(-2.2,-.2,3.42),L(-2.2,.2,3.42),.08,rub,8)
 sweep([L(-.95,0,4.18),L(-.8,0,4.5),L(-.45,0,4.62)],[.2,.15,.04],yellow,8);sweep([L(-.8,.1,4.15),L(-.55,.15,4.4),L(-.25,.15,4.42)],[.18,.13,.03],yellow,8)
 # tiny life ring collar
 ring(L(-.75,0,2.02),V((-.42,0,.9)),1.16,.24,red,28,8,lambda i,j:ivory if (i+2)%7<3 else red)
 return finish(name,o,par)
dk=duck('HT_S012_Duck',(0,0,0),wav)
