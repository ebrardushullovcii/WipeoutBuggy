"""The Dam Horn: a foghorn as big as a truck, on brackets on the side of a bridge.

  python build.py        writes dam-horn.blend and dam-horn-lods.blend next to this file

Metres, Z up. The bell looks along -Y, out over the lake. The origin is where the brackets meet the bridge, 1 m below its road."""
import os,sys
FOLDER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(FOLDER,'..'))
from kit import *
AXIS=.36;ARM=-.75                                                      # height of the bell's middle and of the two arms
OUT_=lambda y,z=AXIS,x=0.:at(x,y,z)@rot('X',90)                         # things that turn around the horn's axis: their +Z looks out over the lake
brass=worn(YELLOW,.45,.8,.13);teal=worn(TEAL,.55,.8,.13);steel=worn(STEEL,.8,.9,.14);red=worn(ORANGE,.4,.8,.12)

def brackets(r):
 for s in (-1,1):
  x=s*1.62;r.box((x,-.09,-.1),(1.05,.2,1.9),steel,None,.05);r.box((x,-.12,-1.75),(.5,.24,1.7),steel,None,.05)
  r.box((x,-3.35,ARM),(.4,6.5,.42),steel,None,.05);r.box((x,-6.62,ARM),(.5,.12,.52),RUST,None,.03)
  if level()==3:continue
  a,b=V((x,-.2,-2.3)),V((x,-4.3,ARM-.12));r.tube([a,b],.17,8,steel);r.tube([V((x,-.2,-1.55)),V((x,-2.1,ARM-.12))],.12,6,steel)
  for u in (-.38,.38):
   for v in (-.85,-.3,.25,.65):bolt(r,face((x+u,-.19,v),(1,0,0),Z),.08,RUST)
 for y in (-1.2,-3.1,-5.6):r.box((0,y,ARM+.05),(3.5,.34,.3),steel,None,.05)
 if level()==3:return
 for y,R in ((-1.2,1.0),(-3.1,1.0)):                                    # straps that hold the tank
  n=seg(14);A=np.linspace(-.35,pi+.35,n);P=[(q*cos(t),y+d,AXIS-.05+q*sin(t)) for q in (R,R+.07) for d in (-.12,.12) for t in A];r.add(P,[[2*n+i,2*n+i+1,3*n+i+1,3*n+i] for i in range(n-1)]+[[i,i+1,2*n+i+1,2*n+i] for i in range(n-1)]+[[n+i,n+i+1,3*n+i+1,3*n+i] for i in range(n-1)],STEEL,False,None,.02,(0,y,AXIS))

def tank(b,r):
 z=AXIS-.05;b.lathe([(.0,.42),(.45,.45),(.8,.62),(.97,.95),(.97,1.55),(.97,2.2),(.97,2.75),(.97,3.35),(.8,3.68),(.45,3.85),(.3,3.87)],22,teal,OUT_(0,z),True,(False,False))
 for y in (.98,3.3):b.lathe([(.96,y-.05),(1.03,y-.05),(1.03,y+.05),(.96,y+.05)],22,CREAM,OUT_(0,z),False,(False,False))
 for s in (-1,1):                                                       # HONK RESPONSIBLY, bent around the tank
  R=.975;put=lambda u,v,d,s=s:V((s*(R+d)*cos(v/R),-2.15+s*u,z+(R+d)*sin(v/R)))
  if level()<3:
   words(b,put,'HONK',1.25,.42,CREAM,0,.32,.03,tol=.008);words(b,put,'RESPONSIBLY',1.5,.3,CREAM,0,-.07,.03,tol=.012)
 if level()==3:return
 # pressure gauge on top, tilted to the road
 G=at(0,-1.95,1.5)@rot('X',-52);b.tube([(0,-2.05,1.25),(0,-2.0,1.5)],.13,8,YELLOW);b.lathe([(.5,-.12),(.56,-.05),(.56,.08),(.5,.12),(.46,.07)],18,[RUST,YELLOW,YELLOW,YELLOW],G,False,(True,False));b.lathe([(.47,.06),(.46,.075)],18,CREAM,G,False,(False,True))
 G=G@rot('Z',180)@at(0,0,.08)
 if level()<2:
  for a0,a1,c in ((205,130,'4f9a6a'),(128,62,YELLOW),(60,-25,'d9361f')):
   n=6;A=[radians(a0+(a1-a0)*i/n) for i in range(n+1)];b.add([(q*cos(t),q*sin(t),.006) for q in (.33,.43) for t in A],[[i,i+1,n+2+i,n+1+i] for i in range(n)],c,False,G,0,(0,0,-1))
  words(b,flat(G),'SORRY',.42,.12,NIGHT,0,-.2,.008,tol=.03);t=radians(-12);N=G@rot('Z',degrees(t));b.add([(-.08,-.03,.02),(.37,0,.02),(-.08,.03,.02)],[[0,1,2]],NIGHT,False,N,0,(0,0,-1));b.lathe([(.05,.0),(.04,.035)],8,NIGHT,G,False,(False,True))

def coil(b):
 """From the tank once around in a big loop, then into the bell."""
 cy,cz,q=-4.75,1.55,1.1;P=[V((-.25,-3.7,AXIS)),V((-.3,-4.2,AXIS))]+[V((-.42+.84*(i/20.),cy-q*sin(tau*i/20.),cz-q*cos(tau*i/20.))) for i in range(1,20)]+[V((.3,-5.3,AXIS)),V((.08,-5.85,AXIS)),V((0,-6.3,AXIS))]
 if level():P=P[::(1,1,2,3)[level()]]+([P[-1]] if (len(P)-1)%(1,1,2,3)[level()] else [])
 n=len(P);R=[.32+.2*(i/(n-1)) for i in range(n)];b.tube(P,R,12,brass,None,True,True)
 if level()<2:
  for i in (1,6,11,16,21):
   k=min(int(i*(n-1)/23),n-2);d=(P[k+1]-P[k-1]).normalized();M=Matrix.Translation(P[k])@d.to_track_quat('Z','Y').to_matrix().to_4x4();b.lathe([(R[k],-.09),(R[k]+.08,-.07),(R[k]+.08,.07),(R[k],.09)],12,ORANGE,M,False,(False,False))

def bell(b,r):
 o=[(.5,6.1),(.62,6.6),(.8,7.1),(1.06,7.6),(1.4,8.05),(1.76,8.42),(1.98,8.62)];i=[(1.72,8.5),(1.36,8.12),(1.,7.62),(.74,7.05),(.5,6.4),(.0,6.3)]
 if level()>1:o=o[::2 if level()==2 else 3];i=i[1::2] if level()==2 else [i[0],i[3],i[5]]
 deep=lambda p:mix('20343f',CREAM,step(-7.,-8.3,p[1])*(.9+.1*noise3(p,1.2)))
 o,i=([(q*(1-.09*step(6.6,8.6,z)),z) for q,z in L] for L in (o,i));M=OUT_(0);b.lathe(o,30,brass,M,True,(False,False))
 b.lathe([(1.77,8.6),(1.9,8.66),(1.95,8.8),(1.91,8.95),(1.77,9.0),(1.63,8.93),(1.55,8.48)],30,red,M,True,(False,False));b.lathe(i,30,deep,M,True,(False,False))
 if level()<2:
  for z,q in ((6.6,.62),(7.6,1.06)):b.lathe([(q-.01,z-.08),(q+.1,z-.07),(q+.16,z+.07),(q+.12,z+.12)],24,ORANGE,M,False,(False,False))
 r.box((0,-6.05,ARM+.42),(1.0,.4,.6),steel,None,.05)
 for s in (-1,1):r.tube([(s*1.55,-6.4,ARM+.15),(s*1.18,-7.8,AXIS-.75)],.1,6,STEEL)

def board(b,r):
 """The sign. The king has read it. That has never stopped him."""
 w,h,z,y=3.12,.77,3.04,-8.83;T=at(0,y,z)@rot('X',5)
 for s in (-1,1):r.tube([(s*1.35,y+.03,z-h+.02),(s*1.3,y+.16,AXIS+1.25)],.1,6,STEEL);r.tube([(s*2.2,y+.05,z-h+.02),(s*.95,-7.75,AXIS+.7)],.08,6,STEEL)
 b.box((0,0,0),(2*w,.16,2*h),dark(ORANGE,.0),T,.05)
 for s in (-1,1):                                                       # front to the lake, back to the road
  M=T@at(0,s*.083,0)@(rot('X',90) if s<0 else rot('Z',180)@rot('X',90));f=flat(M);P=lambda x0,x1,y0,y1,c,d=.015:b.add([(x0,y0,d),(x1,y0,d),(x1,y1,d),(x0,y1,d)],[[0,1,2,3]],c,False,M,0,(0,0,-1))
  g=np.linspace(-w+.1,w-.1,9);cr=worn(CREAM,.35,1.1,.12);dk=worn(STEEL,.3,1.1,.1)
  b.sheet(lambda u,v:M@V((u,v,.015)),g,[.31,.5,h-.09],cr);b.sheet(lambda u,v:M@V((u,v,.015)),g,[-h+.1,-.2,.31],dk)
  if level()==3:continue
  if s<0:words(b,f,'DO NOT BLOW',5.6,.3,'d9361f',0,.5,.04,True,.006,stretch=True);words(b,f,'KELVIN',3.7,.36,YELLOW,0,.045,.03,tol=.007,stretch=True);words(b,f,'THIS MEANS YOU',5.7,.39,YELLOW,0,-.44,.03,tol=.008,stretch=True)
  else:words(b,f,'NOT YOU EITHER',5.6,.3,'d9361f',0,.5,.03,tol=.009,stretch=True);words(b,f,'EYES ON THE',5.7,.36,YELLOW,0,.045,.03,tol=.009,stretch=True);words(b,f,'ROAD, PLEASE',5.7,.39,YELLOW,0,-.44,.03,tol=.009,stretch=True)
 if level()==0:
  for x in (-w+.2,w-.2):
   for v in (-h+.2,h-.2):bolt(b,T@at(x,-.09,v)@rot('X',90),.06,STEEL)

def mouthpiece(b,r):
 """Where one would blow. Somebody put a cork in it."""
 P=[(0,-.7,.5),(0,-.56,1.),(0,-.58,1.7),(0,-.7,2.1)];b.tube([V(p) for p in P],[.2,.2,.19,.22],10,brass)
 if level()==3:return
 M=Matrix.Translation(P[-1])@rot('X',14);b.lathe([(.16,-.1),(.2,.05),(.42,.3),(.5,.42),(.5,.5),(.42,.5),(.34,.38)],16,brass,M,True,(False,False));b.lathe([(.36,.3),(.33,.62),(.43,.95),(.36,1.0)],12,[WOOD,WOOD,light(WOOD,.2)],M,False,(False,True))
 if level()>1:return
 for i in range(16 if level()==0 else 0):                               # chain
  a=tau*i/16;c=M@V((.4*cos(a),.4*sin(a),.14+.04*sin(3*a)));t=V((-sin(a),cos(a),0));k=(Z if i%2 else V((cos(a),sin(a),0)));n=seg(8,6);Q=[c+t*(.115*cos(tau*j/n))+k*(.065*sin(tau*j/n)) for j in range(n)]
  b.tube(Q+[Q[0]],.026,4,'9fb7c0',None,True,False)
 L=M@at(0,.52,-.1);b.box((0,0,0),(.42,.18,.36),YELLOW,L,.04);b.tube([L@V((.13*cos(t),0,.17+.17*sin(t))) for t in np.linspace(0,pi,7)],.035,6,'9fb7c0');b.lathe([(.055,0),(.05,.015)],8,NIGHT,L@at(0,.09,.03)@rot('X',-90),False,(False,True));b.box((0,.095,-.06),(.035,.02,.12),NIGHT,L,.004)
 T=at(-.02,-.2,1.35);T=M@at(.0,.0,.8)@rot('Z',0);D=at(.62,-.36,2.42)@rot('Z',180)@rot('X',90)@rot('Z',9)          # a label on a string, for whoever comes by on the road
 b.tube([M@V((.3,.1,.7)),D@V((-.26,.12,0))],.018,4,CREAM,None,False,False);b.slab([(-.36,0),(-.24,-.19),(.36,-.19),(.36,.19),(-.24,.19)],-.02,.02,CREAM,D);words(b,flat(D),'NICE TRY',.48,.2,'d9361f',.05,0,.028,tol=.02)

def nest(b,t):
 """Somebody lives here. It comes with ear protection."""
 c=V((0,-8.6,-.84));q=Random(4)
 b.lathe([(.3,-.2),(.66,-.12),(.84,.1),(.78,.24),(.6,.18),(.48,.06),(0,.02)],18,lambda p:mix('8a6238',WOOD,noise3(p,3.)),Matrix.Translation(c),False,(True,False),0.,.82)
 if level()<2:
  for i in range(30 if level()==0 else 12):
   a=q.uniform(pi*.93,tau+pi*.07);R=q.uniform(.64,.82);z=q.uniform(-.05,.26);d=V((-sin(a),cos(a),q.uniform(-.35,.35))).normalized()*q.uniform(.22,.42);o=c+V((R*cos(a),R*.82*sin(a),z));t.tube([o-d,o+d],.028,4,q.choice((WOOD,'8a6238','6f4f2c',ALGAE)),None,False,True)
 def muffs(M,R,k,col):
  if level()>1:return
  b.tube([M@V((R*cos(a),0,R*sin(a))) for a in np.linspace(.12,pi-.12,9)],k*.24,6,NIGHT,None,True,False)
  for s in (-1,1):b.lathe([(k,-.02),(k*1.08,k*.4),(k*.7,k*.85)],10,[NIGHT,col],M@at(s*(R-k*.45),0,0)@rot('Y',s*90),False,(True,True))
 if level()==3:b.egg((0,-8.6,-.05),(.36,.4,.75),6,4,WHITE);return
 for x,y,a,m in ((-.31,-.24,14,ORANGE),(.35,-.26,-16,'ff6fa5')):
  E=Matrix.Translation(c+V((x,y,.3)))@rot('Y',a);b.egg((0,0,0),(.19,.19,.26),12,8,lambda p:mix('dfe9e4','9fb7a8',step(.62,.72,noise3(p,7.))),E);muffs(E@at(0,0,.03),.225,.095,m)
 g='8fa3ad';B=Matrix.Translation(c+V((0,.12,.42)));b.egg((0,.1,0),(.42,.6,.4),14,8,lambda p:WHITE,B)                     # the gull
 for s in (-1,1):b.egg((s*.36,.2,.08),(.12,.5,.27),10,6,g,B@rot('Z',s*-6))
 H=B@at(0,-.34,.62);b.egg((0,.04,-.25),(.24,.26,.36),12,6,WHITE,H);b.egg((0,0,.08),(.32,.31,.3),14,9,WHITE,H);muffs(H@at(0,.02,.08),.36,.17,ORANGE)
 for s in (-1,1):
  E=H@at(s*.125,-.245,.13)@rot('Z',s*14);b.egg((0,0,0),(.1,.075,.105),10,6,'fff8e8',E);b.egg((0,-.055,-.02),(.042,.03,.05),8,5,NIGHT,E)
  if level()<2:n=seg(10);P=[(.108*sin(pi/2*j/3)*cos(tau*i/n),.086*sin(pi/2*j/3)*sin(tau*i/n)-.004,.112*cos(pi/2*j/3)+.004) for j in range(4) for i in range(n)];b.add(P,[[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n] for j in range(3) for i in range(n)],'d3dde0',True,E,0,(0,0,0))      # tired
 for k,(z0,c0) in enumerate(((.02,'ff9d2f'),(-.045,'e07a1c'))):
  L=.36-.07*k;b.add([(-.1,-.27,z0+.03),(.1,-.27,z0+.03),(.1,-.27,z0-.035),(-.1,-.27,z0-.035),(-.035,-.27-L,z0-.03),(.035,-.27-L,z0-.03),(.03,-.27-L,z0-.075),(-.03,-.27-L,z0-.075),(0,-.27,z0+.075*(1-k))],[[0,8,4],[8,5,4],[8,1,5],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7]],c0,False,H,0,(0,-.3,z0-.02))

def horn():
 b,r,t,l=Batch(1),Batch(2),Batch(3),Batch(4);brackets(r);tank(b,r);coil(b);bell(b,r);board(b,r);mouthpiece(b,r);nest(b,t)
 r.box((-.0,-3.05,1.5),(.5,.5,.16),STEEL,None,.04);l.lathe([(.19,1.58),(.19,1.78),(.12,1.92),(0,1.95)],10,'ff4a2a',at(0,-3.05),True,(False,False))   # beacon
 return {'enamel':b,'rusty':r,'timber':t,'lamp':l}

def solid():
 """Rounded blocks: nothing on it can catch a wheel."""
 b=Batch();LEVEL[0]=3
 def bar(ring,n=8):
  P=[(R*cos(tau*(i+.5)/n)/cos(pi/n),y,z+R*sin(tau*(i+.5)/n)/cos(pi/n)) for R,y,z in ring for i in range(n)];k=len(ring);m=V((0,(ring[0][1]+ring[-1][1])/2,ring[0][2]))
  b.add(P,[[j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i] for j in range(k-1) for i in range(n)]+[list(range(n)),[(k-1)*n+i for i in range(n)]],CONCRETE,False,None,0,m)
 bar([(1.05,-.45,AXIS-.05),(1.05,-3.9,AXIS-.05)]);bar([(.7,-5.7,AXIS),(1.1,-7.5,AXIS),(1.95,-8.7,AXIS),(1.95,-9.,AXIS)])
 b.box((0,-3.3,ARM-.02),(3.7,6.6,.5),CONCRETE);b.box((0,-.12,-.9),(2*1.62+1.05,.26,3.4),CONCRETE);b.box((0,-4.75,1.55),(1.5,3.1,3.),CONCRETE);b.box((0,-8.83,3.04),(6.25,.35,1.6),CONCRETE);b.box((0,-.6,1.7),(.9,.9,2.6),CONCRETE);LEVEL[0]=0;return b
if __name__=='__main__':deliver(FOLDER,'dam-horn',{'Dam Horn':horn},{'Dam Horn Solid':solid()})
