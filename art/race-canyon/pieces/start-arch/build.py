"""The start of Pipe Dream: an arch made of one enormous water pipe. There's a tap on top. It has never dripped.

  python build.py        writes start-arch.blend and start-arch-lods.blend next to this file

Metres, Z up. The front looks along -Y, at the cars that arrive. The origin is on the road, in the middle under the arch."""
import os,sys
FOLDER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(FOLDER,'..'))
from race_kit import *
MID=17.5;BEAM=12.7;TOP=14.8                                            # middle of a post, height of the pipe across, top edge of the sign
teal=worn(SEA,.35,.6,.13);brass=worn(BRASS,.12,.7,.13);navy=worn(NAVY,.0,.5,.16)
def rock(p):
 """Redwater's layers, a little uneven."""
 z=p[2]+.12*(noise3(p,.9)-.5);return mix(SAND[0] if z<.5 else SAND[1] if z<1.05 else SAND[3] if z<1.3 else SAND[2] if z<1.95 else SAND[1],'ffd9a8',.18*noise3(p,1.6))
def bend(s,n):return [V((s*(MID-2.2+2.2*cos(a)),0,BEAM-2.2+2.2*sin(a))) for a in np.linspace(0,pi/2,n)]

# ---- What stops the car: two posts, the pipe across and its sign
def solid():
 st,pa,br=Batch(1),Batch(2),Batch(3)
 for s in (-1,1):
  x=s*MID;w=1.3;levels=[(-4.,w),(.5,w),(.5,w-.08),(1.1,w-.06),(1.1,w),(1.32,w),(1.32,w-.1),(1.95,w-.08),(1.95,w),(2.42,w-.02),(2.5,w-.12)]
  P=[(x+i*(q if e else q-.14),j*(q-.14 if e else q),z) for z,q in levels for i,j,e in ((-1,-1,1),(-1,-1,0),(1,-1,0),(1,-1,1),(1,1,1),(1,1,0),(-1,1,0),(-1,1,1))];n=len(levels)
  st.add(P,[[8*r+i,8*r+(i+1)%8,8*r+8+(i+1)%8,8*r+8+i] for r in range(n-1) for i in range(8)]+[[8*n-8+i for i in range(8)],[7-i for i in range(8)]],rock,False,None,.02)
  br.lathe([(1.18,2.5),(1.26,2.56),(1.26,2.86),(1.18,2.95),(1.08,3.05)],24,brass,at(x,0),False,(False,False))
  pa.lathe([(1.05,3.),(1.05,4.),(1.05,5.4),(1.05,6.5),(1.05,7.8),(1.05,9.2),(1.05,10.6)],24,teal,at(x,0),True,(False,False))
  for z in (6.6,):br.lathe([(1.04,z-.3),(1.2,z-.28),(1.26,z-.2),(1.26,z+.2),(1.2,z+.28),(1.04,z+.3)],24,brass,at(x,0),False,(False,False))
  br.tube(bend(s,9 if level()<2 else 5),1.12,24,brass,None,True,False)
  br.lathe([(1.05,10.55),(1.34,10.58),(1.38,10.66),(1.38,10.98),(1.34,11.06),(1.1,11.08)],24,brass,at(x,0),False,(False,False))
  br.lathe([(1.05,-.27),(1.34,-.24),(1.38,-.16),(1.38,.16),(1.34,.24),(1.05,.27)],24,brass,at(s*15.1,0,BEAM)@rot('Y',90),False,(False,False))
 pa.tube([(x,0,BEAM) for x in np.linspace(-15.2,15.2,(13,9,5,2)[level()])],1.05,24,teal,None,True,False)
 pa.box((0,-1.33,(10.6+TOP)/2),(29.2,.5,TOP-10.6),worn(GOLD,.15,.5,.1),None,.1);pa.box((0,1.3,12.55),(24,.44,2.9),worn(CREAM,.2,.5,.1),None,.08)
 return {'stone':st,'paint':pa,'brass':br}

# ---- Only to look at
def sign(b,br,lamp):
 F=face((0,-1.585,(10.6+TOP)/2),X,Z);h=(TOP-10.6)/2;g=np.linspace(-14.3,14.3,25 if level()<2 else 9)
 b.sheet(lambda u,v:F@V((u,v,.012)),g,[-h+.3,-.7,.7,h-.3],navy)
 if level()<3:
  b.sheet(lambda u,v:F@V((u,v+.16*sin(u*1.3)+.1*sin(u*.57),.02)),np.linspace(-14.3,14.3,69 if level()==0 else 35),[-h+.42,-h+.78],SEA)
  b.sheet(lambda u,v:F@V((u,v+.16*sin(u*1.3)+.1*sin(u*.57),.026)),np.linspace(-14.3,14.3,69 if level()==0 else 35),[-h+.78,-h+.9],CREAM)
 for t,x,w,c in (('PIPE',-8.1,10.2,CREAM),('DREAM',5.75,14.,GOLD)):words(b,flat(F),t,w,2.85,c,x,.14,.32,True,.006,edge=dark(CORAL,.15))
 if level()<2:
  n=19 if level()==0 else 10
  for j in (-1,1):
   for i in range(n):lamp.egg((0,0,.02),(.13,.13,.1),8,4,'ffe9b0',F@at(-14.1+28.2*i/(n-1),j*(h-.15),.0))
 K=face((0,1.52,12.55),-X,Z);quad(b,K,-11.7,11.7,-1.2,1.2,.012,CORAL)
 words(b,flat(K),'WRONG WAY.  STILL DRY.',21.6,1.7,CREAM,0,0,.07 if level()<2 else .04,level()==0,.008)

def tap(b,br,paint):
 """The reason why everybody is here."""
 x0,x1,z0=-2.1,1.3,13.7;R=(x1-x0)/2;c=(x0+x1)/2;zc=18.3
 flange(br,at(x0,0,z0+.12),.4,1.05,.34,BRASS,8);n=(13,9,7,5)[level()]
 path=[V((x0,0,z0)),V((x0,0,15.2)),V((x0,0,17.))]+[V((c-R*cos(a),0,zc+R*sin(a))) for a in np.linspace(0,pi,n)]+[V((x1,0,17.85))]
 br.tube(path,[.62]*3+[.6]*n+[.6],18,brass,None,True,False);br.lathe([(.55,-.2),(.62,-.52),(.82,-.5),(.86,-.3),(.82,-.06),(.6,0)],18,[NIGHT,dark(BRASS,.3),light(BRASS,.3),BRASS,light(BRASS,.2)],at(x1,0,17.9),False,(True,False))
 for z in (15.35,16.9):br.lathe([(.6,z-.16),(.76,z-.12),(.76,z+.12),(.6,z+.16)],18,light(BRASS,.18),at(x0,0),False,(False,False))
 T=at(x0,0,16.1)@rot('X',90);br.tube([(x0,0,16.1),(x0,-1.12,16.1)],.24,8,BRASS);wheel(paint,at(x0,-1.15,16.1)@rot('X',90),.92)
 if level()<2:                                                          # a cobweb between the pipe and the spout
  for k in range(3):q=.45+.4*k;br.tube([V((c-(R-.55)*cos(a)*q/1.25,0,zc+(R-.62)*sin(a)*q/1.25-.02*k)) for a in np.linspace(.25,pi-.25,7)],.014,3,'efe6d2',None,False,False)
  for a in np.linspace(.35,pi-.35,5):br.tube([(c,0,zc),(c-(R-.58)*cos(a),0,zc+(R-.58)*sin(a))],.014,3,'efe6d2',None,False,False)
 T=at(1.3,-.35,TOP+.02);paint.box((0,.1,.06),(2.6,1.9,.12),'ff8fa0',T,.03)
 if level()<2:
  for i in (-1,0,1):paint.box((i*.8,.1,.125),(.28,1.9,.012),CREAM,T,.002)
 duck(b,T@at(0,.3,.1)@Matrix.Scale(.95,4),27,'38c4c0',False,44,24)

def lamps(k):
 """READY, THIRSTY, GO. Three lamps with a name each, so the game can light them one after the other."""
 def f():
  g=Batch(20+k);x=-10.9+2.45*k;c=('c4200c','d07a00','0c9038')[k];M=at(x,-1.33,16.75)@rot('X',90);g.lathe([(.78,.14),(.74,.3),(.5,.42),(.1,.47)],20,c,M,True,(False,True));return {'lamp':g}
 return f
def lampbox(b,br):
 b.box((-8.45,-.95,16.55),(7.6,.7,2.6),navy,None,.12);F=face((-8.45,-1.31,16.55),X,Z)
 for x in (-11.2,-5.7):br.tube([(x,-.95,TOP-.1),(x,-.95,15.4)],.14,8,BRASS)
 for k,t in enumerate(('READY','THIRSTY','GO!')):
  M=at(-10.9+2.45*k,-1.3,16.75)@rot('X',90);br.lathe([(.8,0),(1.0,.02),(1.02,.2),(.92,.26),(.8,.12)],20,[BRASS,light(BRASS,.2)],M,False,(False,False))
  if level()<2:                                                          # little sun hoods, it's hot up here
   n=9;A=np.linspace(.35,pi-.35,n);P=[M@V((q*cos(a),q*sin(a),z)) for q,z in ((1.0,.1),(1.08,.75)) for a in A];b.add(P,[[i,i+1,n+i+1,n+i] for i in range(n-1)],GOLD,False);P=[M@V((q*cos(a),q*sin(a),z)) for q,z in ((.97,.1),(1.04,.73)) for a in A];b.add(P,[[i,n+i,n+i+1,i+1] for i in range(n-1)],dark(GOLD,.35),False)
  if level()<3:words(b,flat(F),t,2.05,.36,CREAM,-2.45+2.45*k,-1.02,.03,tol=.02)

def washing(b,br):
 """Everything dries fast here. That's the problem."""
 for s in (-1,1):
  x=s*16.4;br.tube([(x,.15,13.4),(x,.15,19.7)],[.16,.1],8,BRASS);br.egg((x,.15,19.8),(.24,.24,.24),9,6,GOLD)
  a,e=V((x,.15,19.35)),V((s*.6-.4,.15,20.1))
  L=lambda t,a=a,e=e:a.lerp(e,t)-Z*(4*t*(1-t)*.95);br.tube([L(t) for t in np.linspace(0,1,(13,8,5,3)[level()])],.045,5,CREAM,None,False,False)
  things=[('towel',.1,1.5,(CORAL,CREAM)),('trunks',.25,1.5,(GOLD,CORAL)),('sock',.36,.6,(SEA,CREAM)),('sock',.43,.6,(SEA,CREAM)),('towel',.56,1.7,('38c4c0',CREAM)),('trunks',.72,1.5,('ff8fa0',NAVY))] if s<0 else [('towel',.09,1.7,(GOLD,CREAM)),('sock',.21,.6,(CORAL,CREAM)),('trunks',.32,1.6,(SEA,GOLD)),('towel',.48,1.5,('ff8fa0',CREAM)),('sock',.6,.6,(NAVY,GOLD)),('trunks',.72,1.4,(CORAL,CREAM))]
  for k,(kind,t,w,(c,c2)) in enumerate(things):
   p=L(t);d=(L(t+.02)-L(t-.02)).normalized();ph=k*1.7+s;wave=lambda u,v,h:Y*(.16*v*sin(u*4+ph+v*3)+.1*v)
   if kind=='towel':h=1.95;cloth(b,lambda u,v:p+d*((u-.5)*w)-Z*(h*v)+wave(u,v,h),5,6,lambda u,v:c2 if (int(v*6)%3==1) else c)
   elif kind=='trunks':
    h=1.25
    for q in (-1,1):cloth(b,lambda u,v,q=q:p+d*(q*(.02+(w/2-.02)*(1+.16*v)*(u if q>0 else 1-u)+.05*v))*1.-Z*(h*v)+wave(u*.5*q,v,h),3,5,lambda u,v:c2 if v<.2 or v>.8 else c)
   else:
    h=1.15;cloth(b,lambda u,v:p+d*((u-.5)*w*.75+(max(v-.62,0)*1.5*w))-Z*(h*v-max(v-.62,0)*.5*u)+wave(u,v,h),2,5,lambda u,v:c2 if v<.2 or v>.8 else c)
   if level()==0:
    for q in (-.42,.42):b.box(tuple(p+d*(q*w*(.9 if kind!='sock' else .6))),(.07,.12,.24),WOOD,None,.01)

def posts(b,br,cd):
 # left: a wheel that has been turned as far as it goes. right: how much water there is
 W=at(-MID,-1.62,4.75)@rot('X',90);br.tube([(-MID,-.9,4.75),(-MID,-1.62,4.75)],.2,8,BRASS);flange(br,at(-MID,-1.06,4.75)@rot('X',90),.2,.5,.2,BRASS,6);wheel(b,W,.98,CORAL,GOLD,.12)
 G=at(MID,-1.32,4.85)@rot('X',90);br.tube([(MID,-.9,4.85),(MID,-1.3,4.85)],.35,8,BRASS);br.lathe([(1.02,-.12),(1.12,-.04),(1.12,.12),(1.0,.2),(.94,.1)],24,[BRASS,light(BRASS,.2)],G,False,(True,False));b.lathe([(.95,.08),(.95,.1)],24,'fff6e2',G,False,(False,True))
 if level()<3:
  for a0,a1,c in ((215,160,CORAL),(158,92,GOLD),(90,-35,SEA)):
   A=[radians(a0+(a1-a0)*i/6) for i in range(7)];b.add([(q*cos(t),q*sin(t),.115) for q in (.6,.86) for t in A],[[i,i+1,8+i,7+i] for i in range(6)],c,False,G,0,(0,0,-1))
  t=radians(206);N=G@at(0,0,.15)@rot('Z',206);b.add([(-.16,-.08,0),(.78,0,0),(-.16,.08,0)],[[0,1,2]],NIGHT,False,N,0,(0,0,-1));b.lathe([(.12,.1),(.1,.2)],10,NIGHT,G,False,(False,True));words(b,flat(G),'WATER',.9,.24,NIGHT,0,-.42,.125,tol=.02)
 # LOST and REWARD, on both plinths
 for s,A,B_,c in ((-1,'LOST','ALL OUR WATER',CORAL),(1,'REWARD','SOME WATER',SEA)):
  P=at(s*MID,-1.29,1.25)@rot('X',90)@rot('Z',-3*s);b.box((0,0,.05),(1.9,1.72,.1),'fff1d8',P,.02);f=flat(P@at(0,0,.1))
  if level()<3:words(b,f,A,1.6,.5,c,0,.5,.012,tol=.012);words(b,f,B_,1.62,.24,NAVY,0,-.64,.012,tol=.02)
  if level()<2:
   D=P@at(0,-.12,.112)
   if s<0:                                                               # a portrait of a drop
    n=seg(16,8);b.add([(0,0,0)]+[(.24*cos(a)*(1-.55*max(sin(a),0)**2),(.24*sin(a) if sin(a)<0 else .42*sin(a)),0) for a in [tau*i/n for i in range(n)]],[[0,1+i,1+(i+1)%n] for i in range(n)],'38a8d8',False,D,0,(0,0,-1))
   else:b.lathe([(.24,0),(.24,.02)],14,GOLD,D,False,(False,True));words(b,flat(D),'1',.2,.26,CORAL,0,0,.03,tol=.03)
   b.lathe([(.07,.1),(.05,.15)],6,CORAL,P@at(0,.8,0),False,(False,True))
 # repairs
 if level()<3:
  for x,a in ((-6.2,42),(9.4,50)):                                        # sticking plasters on the pipe, seen from behind and above
   for k in (-1,1):
    M=at(x,0,BEAM)@rot('X',-a+22)@at(0,0,1.065)@rot('Z',45*k);q=np.linspace(-.75,.75,5);b.sheet(lambda u,v,M=M:M@V((u,v,-(v**2+(u*.7)**2)*.42+.02*(k+1))),q,[-.2,0,.2],'f0b58a')
  M=at(MID,1.02,8.4)@rot('X',-90)
  cd.lathe([(.07,.4),(.07,1.5),(.03,1.56)],8,WOOD,M,False,(False,True));b.lathe([(.46,0),(.44,.12),(.26,.34),(.1,.44)],14,CORAL,M,True,(False,True))   # a plunger that somebody forgot

def trim():
 b,br,lamp,cd=Batch(4),Batch(5),Batch(6),Batch(7);sign(b,br,lamp);tap(b,br,b);lampbox(b,br);counter(b,lamp,face((8.7,-.95,16.35),X,Z),'000')
 for x in (6.2,11.2):br.tube([(x,-1.,TOP-.1),(x,-1.,15.3)],.14,8,BRASS)
 washing(b,br);posts(b,br,cd);return {'paint':b,'brass':br,'lamp':lamp,'cedar':cd}
MODELS={'Race derby • START':solid,'Start arch • trim':trim,**{'Start lamp %d'%(k+1):lamps(k) for k in range(3)}}
if __name__=='__main__':save(FOLDER,'start-arch',MODELS,('Race derby • START',))
