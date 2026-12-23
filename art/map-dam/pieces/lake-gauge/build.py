"""The Lake Gauge: a giant ruler in the lake bed that shows how much lake is left, and the grumpy duck that sinks with it.

  python build.py        writes lake-gauge.blend and lake-gauge-lods.blend next to this file

Metres, Z up, front is -Y. The gauge's origin is on the ground in the middle of its foot, the duck's in the middle of its ring at the waterline.
The duck slides up and down the ruler: nothing below 19 m reaches further out than its swim ring's hole allows."""
import os,sys
FOLDER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(FOLDER,'..'))
from kit import *
LINE=17.;W,T=.85,.27                                                   # the old water line, half the ruler's width and thickness
ZONES=[(17.,22.,TEAL,'LAKE',CREAM,'20'),(12.,17.,'a9e0cf','LESS LAKE',NIGHT,'15'),(7.,12.,YELLOW,'PUDDLE',NIGHT,'10'),(2.,7.,ORANGE,'BATHTUB',CREAM,'5')]
FOOT,TOP=1.3,21.15
def under(col,strong=.5):return drowned(worn(col,.35),LINE,strong)

def ruler(b,r):
 zs=sorted({round(z,3) for z in np.arange(FOOT-.1,TOP,(.25,.5,1.25,5.)[level()])}|{TOP,17.,12.,7.,2.}|({16.9,17.12} if level()<2 else set()))
 strip=-W+.44;us=[-W+.07,strip]+([strip+.4,strip+.8] if level()<2 else [])+[W-.07];zone=lambda z:next((c for a,_,c,*_ in ZONES if z>=a),RUST)
 for s in (-1,1):                                                      # the two wide faces, each drawn from its own left to its own right
  put=lambda u,z,s=s:V((-s*u,s*T,z)) if s>0 else V((u,-T,z))
  for z0,z1 in zip(zs,zs[1:]):
   m=(z0+z1)/2;b.sheet(put,us[:2],[z0,z1],under(CREAM,.62));b.sheet(put,us[1:],[z0,z1],under(zone(m),.5))
  P=lambda u,v,d,s=s:put(u,v)+V((0,s*d,0));d=.012
  def bar(u0,u1,z0,z1,c,d=d):b.add([P(u0,z0,d),P(u1,z0,d),P(u1,z1,d),P(u0,z1,d)],[[0,1,2,3]],c,False,None,.02)
  if level()<3:                                                         # ticks, a long one every metre
   h=2.
   while h<TOP-.1:
    k=round(h*4);long=k%4==0
    if long or level()==0 or (level()==1 and k%2==0):bar(-W+.07,-W+(.4 if long else .28 if k%2==0 else .19),h-(.04 if long else .022),h+(.04 if long else .022),NIGHT)
    h+=.25
  for z,_,c,word,ink,num in ZONES:
   bar(-W+.07,W-.07,z-.13,z+.03,NIGHT,.016)
   if level()==3:continue
   words(b,lambda u,v,d:P(u+.215,v,d),num,1.05,.8,ink,0,z+.62,.02,tol=.006,stretch=len(num)>1)
   lines=[] if z==17 else [(word,0.,.92)] if ' ' not in word else [(q,(.285,-.285)[i],.49) for i,q in enumerate(word.split())]      # read from the bottom up, above the duck's cap
   for q,v0,h in lines:words(b,lambda u,v,d,z=z:P(.215-v,z+3.43+u,d),q,2.7,h,ink,0,v0,.02,tol=.006,stretch=True)
 # the narrow sides: a survey pole, orange and cream every metre
 for s in (-1,1):
  for z0,z1 in zip(zs,zs[1:]):
   c=under(ORANGE if floor((z0+z1)/2)%2 else CREAM,.6);b.sheet(lambda u,z,s=s:V((s*W,s*u,z)),[-T+.07,T-.07],[z0,z1],c)
 for i in (-1,1):                                                       # cut steel corners hold the boards together
  for j in (-1,1):
   for z0,z1 in zip(zs[::4 if level()==0 else 2]+[TOP],(zs[::4 if level()==0 else 2]+[TOP])[1:]):
    if z1-z0<1e-6:continue
    a,c=V((i*(W-.075),j*(T+.022),0)),V((i*(W+.022),j*(T-.075),0));k=V((i*(W+.022),j*(T+.022),0));k1,k2=V((i*(W-.03),j*(T+.022),0)),V((i*(W+.022),j*(T-.03),0));a0,c0=V((a.x,j*(T-.01),0)),V((i*(W-.01),c.y,0));P=[q+Z*z for q in ((a0,a,k1,k2,c,c0) if level()<2 else (a,k,c)) for z in (z0,z1)]
    r.add(P,[[q,q+1,q+3,q+2] for q in range(0,len(P)-2,2)],drowned(worn(STEEL,.9),LINE,.4),False,None,.02,(i*(W-.04),j*(T-.04),(z0+z1)/2))
 b.box((0,0,TOP+.05),(2*W+.16,2*T+.16,.18),YELLOW,None,.05)             # a brass end, as on every good ruler
 # the kid whose lake it was not: height marks on the back, and one much further up
 if level()==0:
  P=lambda u,v,d:V((-u,T+d,v))
  for z,t,w in ((3.32,'KELVIN, AGE 6',1.02),(3.72,'KELVIN, AGE 7',1.02),(18.45,'KELVIN, TODAY',1.1)):
   b.add([P(-.38,z,.016),P(.77,z+.02,.016),P(.77,z+.05,.016),P(-.38,z+.03,.016)],[[0,1,2,3]],CREAM,False,None,0);words(b,P,t,w,.16,CREAM,.2,z+.155,.018,tol=.035)

def foot(c,b,r):
 """A round concrete foot: what cars hit. At most 2.4 m thick."""
 R=1.17;col=drowned(worn(CONCRETE,.3,.9,.16),LINE,.8);prof=[(1.2,-1.5),(1.2,.12),(R,.17),(R,.95),(1.2,1.0),(1.2,1.12),(1.06,FOOT)] if level()<2 else [(1.19,-1.5),(1.19,1.1),(1.06,FOOT)]
 n=32;c.lathe(prof,n,col,None,True,(False,True))
 r.box((0,0,FOOT+.08),(2*W+.2,2*T+.32,.2),drowned(worn(STEEL,.9),LINE,.5),None,.04)
 for i in (-1,1):
  for j in (-1,1):bolt(r,at(i*.72,j*.37,FOOT+.18),.05,RUST)
 round_=lambda a0,z0:(lambda u,v,d:V(((R+d)*sin(a0+u/R),-(R+d)*cos(a0+u/R),z0+v)))
 if level()<3:
  for a in (0,tau/3,2*tau/3):words(b,round_(a,.56),'OOPS',1.95,.62,ORANGE,0,0,.075,True,.005,dark(RUST,.35))
  for a in (tau/6,tau/2,5*tau/6):
   F=round_(a,.56);fishbone(b,F)
 q=Random(3)
 for i in range(9):
  a=q.uniform(0,tau);z=q.choice((.12,.2,1.0,1.06));mussels(b,face(V((R*sin(a)*1.02,-R*cos(a)*1.02,z)),(cos(a),sin(a),0),Z),7,.1,i)
 for a,z in ((.62,.2),(2.6,1.0),(4.45,.25)):starfish(b,face(V((R*sin(a)*1.03,-R*cos(a)*1.03,z)),(cos(a),sin(a),0),Z),.17,'ff8a5c')
def fishbone(b,F):
 if level()>1:return
 q=lambda P,c=CREAM:b.add([F(x,y,.035) for x,y in P],[list(range(len(P)))],c,False,None,0)
 q([(-.2,-.018),(.2,-.018),(.2,.018),(-.2,.018)]);q([(-.34,-.12),(-.2,0),(-.34,.12)]);q([(.17,-.11),(.36,-.03),(.36,.03),(.17,.11)])
 for x in (-.1,0,.09):q([(x-.02,-.1),(x+.02,-.1),(x+.02,.1),(x-.02,.1)])

def crown(b,r):
 """The big LAKE board above the full lake, and the lookout."""
 z,w,h,t=20.05,1.96,.86,.44
 for s in (-1,1):
  M=face((0,s*t,z),(-s,0,0),Z);f=flat(M);o=[(-w,-h),(w,-h),(w,h),(-w,h)];c=.16;O=[(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)]
  I=[(x*(w-.13)/w,y*(h-.13)/h) for x,y in O];P=[V((*p,0)) for p in O]+[V((*p,.05)) for p in O]+[V((*p,.05)) for p in I]+[V((*p,.0)) for p in I]
  b.add(P,[[k*8+i,k*8+(i+1)%8,k*8+8+(i+1)%8,k*8+8+i] for k in range(3) for i in range(8)],[ORANGE]*8+[light(ORANGE,.12)]*8+[dark(ORANGE,.3)]*8,False,M,.02);tl=worn(TEAL,.0,.8,.14)
  b.add([V((*p,.0)) for p in I]+[V((0,0,0))],[[i,(i+1)%8,8] for i in range(8)],tl,False,M,0)
  if level()<3:words(b,f,'LAKE',3.25,1.2,CREAM,0,0,.13,True,.014,dark(TEAL,.55))
  if level()==0:
   for x in (-1.74,1.74):
    for y in (-.64,.64):bolt(b,M@at(x,y,.0),.06,YELLOW)
 c=.16;O=[(-w+c,-h),(w-c,-h),(w,-h+c),(w,h-c),(w-c,h),(-w+c,h),(-w,h-c),(-w,-h+c)];b.add([(x,y,z+q) for y in (-t,t) for x,q in O],[[i,(i+1)%8,8+(i+1)%8,8+i] for i in range(8)],dark(ORANGE,.12),False,None,.02,(0,0,z))
 lookout(b)
def lookout(b):
 """A fish on top with a telescope. It is looking for the lake."""
 M=at(-.1,0,21.62)@rot('Z',-62);k='ff8f3a'
 b.egg((0,0,0),(.2,.4,.29),12,8,lambda p:mix(CREAM,k,step(21.46,21.66,p[2])),M)
 for s in (-1,1):
  b.egg((s*.13,-.17,.12),(.085,.09,.1),8,5,WHITE,M);b.egg((s*.155,-.245,.12),(.042,.03,.05),6,4,NIGHT,M)
  if level()<2:b.add([(s*.18,-.05,-.02),(s*.42,.08,.12),(s*.38,.16,-.08)],[[0,1,2],[2,1,0]],RUST,False,M,0)
 if level()<3:
  T=[(0,.36,.0),(0,.62,.26),(0,.56,.02),(0,.62,-.2)];b.add([(x+q[0],q[1],q[2]) for x in (-.03,.03) for q in T],[[0,1,2],[0,2,3],[6,5,4],[7,6,4],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]],RUST,False,M,0,(0,.5,0))
  b.add([(0,-.1,.27),(0,.12,.42),(0,.24,.2),(.04,.05,.26),(-.04,.05,.26)],[[0,3,1],[3,2,1],[0,1,4],[4,1,2]],RUST,False,M,0,(0,.05,.1))
  R=M@at(.14,-.26,.13)@rot('X',84);b.lathe([(.05,0),(.055,.2),(.075,.2),(.075,.4),(.1,.4),(.1,.62),(.085,.62)],10,[YELLOW,YELLOW,STEEL,STEEL,YELLOW,YELLOW],R,False,(True,False));b.lathe([(.09,.6),(.0,.6)],10,NIGHT,R,False,(False,False))
 b.lathe([(.16,-.36),(.13,-.24)],8,STEEL,M,False,(False,True))
def growth(b):
 """Mussels, starfish and weed below the old water line. All of it stays inside the duck's ring."""
 q=Random(11)
 for i in range(30):                                                    # crowded at the bottom, a few brave ones near the top
  z=1.6+15.1*q.random()**1.5;s=q.choice((-1,1));k=q.random()
  if k<.45:mussels(b,face(V((s*(W+.0),q.uniform(-.12,.12),z)),(0,s,0),Z),6,.085,50+i)
  else:
   e=q.choice((-1,1));mussels(b,face(V((e*.72,s*(T+.02),z)),(-s,0,0),Z),7,.08,50+i)
 for z,u,s in ((9.05,.7,1),(14.4,-.7,1),(5.2,.68,-1),(2.6,-.7,-1),(11.3,.7,-1)):starfish(b,face(V((u,s*(T+.02),z)),(-s,0,0),Z),.15,'f2688c')
 for i,(z,x,s) in enumerate(((16.8,-.72,-1),(16.8,.72,1),(11.85,-.72,-1),(11.8,-.74,1),(6.85,-.72,-1),(6.8,.7,1),(9.3,-.72,-1))):weed(b,(x,s*(T+.03),z),(0,s,0),3,.8,i)
def gauge():
 b,c,r=Batch(1),Batch(2),Batch(3);foot(c,b,r);ruler(b,r);crown(b,r);growth(b);return {'enamel':b,'concrete':c,'rusty':r}

# ================================================================ the duck
YOLK='ffcf2e';BEAK='f26a24';PINK='ff6fa5'
def duck():
 """The ruler goes right through its middle, so it can only go up and down. It has noticed."""
 b=Batch(7);b.torus(1.19,.3,30,9,[ORANGE,CREAM]*3)
 fluff=lambda p:mix(YOLK,'e8962a',.55*step(.45,-.05,p[2])+.12*noise3(p,3.))
 b.egg((0,.04,.36),(1.04,1.1,.62),18,9,fluff)                           # body, squeezed into the ring
 for a,l,h in ((0,.5,.62),(.3,.42,.5),(-.3,.42,.5))[:3 if level()<3 else 1]:                       # tail, on the other side of the ruler
  M=at(0,.86,.55)@rot('Z',degrees(a))@rot('X',38);b.egg((0,.28,0),(.17,l*.85,.12),7,4,fluff,M)
 H=at(0,-.8,1.25)@rot('X',7);b.egg((0,.02,-.38),(.44,.4,.4),12,6,fluff,at(0,-.8,1.25))
 b.egg((0,0,0),(.55,.48,.48),16,9,lambda p:mix(YOLK,'f7a92e',.3*step(1.3,.9,p[2])),H)
 if level()<3:
  for s in (-1,1):b.egg((s*.33,-.22,-.14),(.19,.17,.14),9,6,lambda p:mix(YOLK,'ff9a4a',.55),H)       # cheeks full of anger
 face_(b,H);cap(b,H);arms(b,fluff)
 if level()<2:
  R=1.19;put=lambda a0,z0:(lambda u,v,d:(lambda q,a:V((cos(a)*(R+(.3+d)*cos(q)),sin(a)*(R+(.3+d)*cos(q)),(.3+d)*sin(q))))(z0+v/.3,a0+u/(R+.3)))
  words(b,put(-pi/2,-.12),'NOT FUNNY',1.3,.24,NIGHT,0,0,.012,tol=.02);words(b,put(pi/2,-.12),"KELVIN'S FAULT",1.34,.2,NIGHT,0,0,.012,tol=.035)
 V_=at(1.06,.62,.2)@rot('Z',30)@rot('Y',50);b.lathe([(.06,.1),(.05,.2),(.075,.2),(.075,.25)],8,CREAM,V_,False,(False,True));return {'enamel':b}
def face_(b,H):
 for s in (-1,1):
  E=H@at(s*.215,-.375,.09)@rot('Z',s*12);b.egg((0,0,0),(.165,.11,.175),12,6,WHITE,E);b.egg((-s*.045,-.088,-.035),(.068,.04,.078),10,6,NIGHT,E)
  if level()<2:b.egg((-s*.07,-.122,.0),(.02,.012,.022),6,4,WHITE,E)
  # a heavy lid that hangs lower towards the beak
  n=seg(12);m=(4,3,2,1)[level()];L=E@rot('Y',-s*20);P=[(1.1*.165*sin(pi/2*j/m*1.02)*cos(tau*i/n),1.14*.11*sin(pi/2*j/m*1.02)*sin(tau*i/n)-.004,1.08*.175*cos(pi/2*j/m*1.02)+.012) for j in range(m+1) for i in range(n)]
  if level()<3:b.add(P,[[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n] for j in range(m) for i in range(n)],'f2ab24',True,L,0,(0,0,0));b.add([P[m*n+i] for i in range(n)],[list(range(n))[::-1]],dark('d98a1c',.2),False,L,0)
  B=H@at(s*.2,-.47,.225)@rot('Y',-s*26)
  b.box((0,0,0),(.36,.11,.095),'b0541c',B,.03)                               # brow
 # beak: broad, with corners that hang down
 n=(9,7,5,3)[level()];t=np.linspace(-1,1,n);droop=lambda x:-.11*abs(x)**1.8
 top=[(.27*x,-.36-.05*(1-x*x),-.03+.09*(1-x*x)+droop(x)) for x in t];lip=[(.3*x,-.47-.33*sqrt(max(0,1-x*x)),-.13+.035*(1-x*x)+droop(x)*1.25) for x in t];low=[(.265*x,-.45-.25*sqrt(max(0,1-x*x)),-.18+droop(x)*1.2) for x in t];jaw=[(.2*x,-.36-.12*(1-x*x),-.27+droop(x)*.7) for x in t]
 lo2=[(p[0],p[1]+.02,p[2]-.035) for p in lip]
 def strip(A,B,c,mid):b.add(A+B,[[i,i+1,n+i+1,n+i] for i in range(n-1)],c,True,H,0,mid)
 strip(top,lip,lambda p:BEAK,(0,-.4,-.2));strip(lip,lo2,'c94a14',(0,-.4,-.15));strip(lo2,low,'8a2f16',(0,-.4,0));strip(low,jaw,'d9561a',(0,-.36,-.1))
 if level()<2:
  for s in (-1,1):b.egg((s*.07,-.56,.005),(.022,.03,.014),6,4,'8a2f16',H)
def cap(b,H):
 """A shower cap. This was supposed to be a bath."""
 K=H@at(0,.03,.14)@rot('X',-13);n=22;b.lathe([(.5,.02),(.575,.05),(.565,.12),(.555,.2),(.5,.36),(.36,.49),(.18,.55),(0,.565)][::1 if level()<3 else 3]+[(0,.565)]*(level()==3),n,lambda p:PINK,K,True,(False,False))
 if level()==3:return
 m=seg(26,8);P=[((.535+.05*(i%2)+k)*cos(tau*i/m),(.535+.05*(i%2)+k)*.94*sin(tau*i/m),z) for k,z in ((-.02,.1),(.055,.04),(-.03,-.02)) for i in range(m)];b.add(P,[[j*m+i,j*m+(i+1)%m,j*m+m+(i+1)%m,j*m+m+i] for j in (0,1) for i in range(m)],[light(PINK,.55) if i%2 else light(PINK,.35) for j in (0,1) for i in range(m)],False,K,0,(0,0,.04))
 if level()<2:
  q=[(a,h) for h,k,o in ((.2,7,0),(.38,5,.4)) for a in [tau*i/k+o for i in range(k)]]
  for a,h in q:
   r=float(np.interp(h,[.12,.2,.36,.49],[.565,.555,.5,.36]));nrm=V((cos(a),sin(a),.25 if h<.3 else .9)).normalized();D=K@Matrix.Translation((r*cos(a),r*sin(a),h))@nrm.to_track_quat('Z','Y').to_matrix().to_4x4();b.lathe([(.075,-.03),(.07,.012)],8,CREAM,D,False,(False,True))
def arms(b,fluff):
 """Two wings, crossed. Nobody has ever been this disappointed in a lake."""
 for s,y,z,up in ((1,-1.13,.62,.0),(-1,-1.27,.55,.03)):
  K=[(s*.62,-.2,.62),(s*.9,-.62,.6),(s*.78,-1.02,.52),(s*.28,y-.02,z-.02),(-s*.2,y-.03,z+.07),(-s*.5,y+.06,z+.18)];KR=[.1,.19,.22,.2,.17,.07];m=seg(8,5);g=(2,2,1,1)[level()];Q=[];R=[]
  for i in range(5):                                                    # a smooth line through the points
   a,p,q,e=(V(K[min(max(i+k,0),5)]) for k in (-1,0,1,2))
   for t in [k/g for k in range(g)]:Q.append(.5*(2*p+(q-a)*t+(2*a-5*p+4*q-e)*t*t+(3*p-a-3*q+e)*t**3));R.append(KR[i]*(1-t)+KR[i+1]*t)
  Q.append(V(K[5]));R.append(KR[5]);n=len(Q);pts=[]
  for i,p in enumerate(Q):
   t=(Q[min(i+1,n-1)]-Q[max(i-1,0)]).normalized();u=(Z-t*Z.dot(t)).normalized();w=t.cross(u);pts+=[p+u*(R[i]*cos(tau*k/m))+w*(R[i]*.62*sin(tau*k/m)) for k in range(m)]
  c=lambda p:mix('f7b52a','e8962a',step(.75,.35,p[2]));F=[]
  for i in range(n-1):
   for k in range(m):
    f=[i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k];mid=sum((pts[q] for q in f),V())/4;F.append(f if (pts[f[1]]-pts[f[0]]).cross(pts[f[2]]-pts[f[1]]).dot(mid-(Q[i]+Q[i+1])/2)>0 else f[::-1])
  b.add(pts,F,c,True,None,0);b.add(pts[-m:],[list(range(m))],c,True,None,0,Q[-2]);Q=[Q[-1]]*6
  if level()<2:                                                         # three feathers at the end
   for k,(dx,dz) in enumerate(((0,.1),(.06,.0),(.02,-.09))):M=Matrix.Translation(Q[5]+V((s*dx,-.01,dz)))@rot('Y',s*(28-30*k));b.egg((-s*.06,0,0),(.17,.065,.06),6,4,c,M)

def solid():
 b=Batch();n=16;P=[(1.2*cos(tau*i/n),1.2*sin(tau*i/n),z) for z in (-1.5,1.1) for i in range(n)]+[(1.05*cos(tau*i/n),1.05*sin(tau*i/n),FOOT) for i in range(n)]
 b.add(P,[[k*n+i,k*n+(i+1)%n,k*n+n+(i+1)%n,k*n+n+i] for k in (0,1) for i in range(n)]+[[2*n+i for i in range(n)],list(range(n))[::-1]],CONCRETE,False,None,0)
 LEVEL[0]=3;b.box((0,0,(FOOT+22)/2-.4),(2*W+.05,2*T+.05,22-FOOT-.6),CONCRETE);b.box((0,0,20.05),(3.92,.98,1.72),CONCRETE);LEVEL[0]=0;return b
if __name__=='__main__':deliver(FOLDER,'lake-gauge',{'Lake Gauge':gauge,'Lake Gauge Duck':duck},{'Lake Gauge Solid':solid()})
