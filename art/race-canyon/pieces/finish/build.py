"""The finish of Pipe Dream: a sluice gate of the dam, pulled up high enough to drive under. The water is here. All of it.

  python build.py        writes finish.blend and finish-lods.blend next to this file

Metres, Z up. The front looks along -Y, at the cars that arrive. The origin is on the road, in the middle under the gate."""
import os,sys
FOLDER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(FOLDER,'..'))
from race_kit import *
MID=17.5;LOW,HIGH=10.6,14.7                                            # middle of a post, lower and upper edge of the gate
steel=worn(STEEL,.35,.6,.14);orange=worn(ORANGE,.35,.6,.12);cream=worn(CREAM,.15,.7,.1);FIELD=worn(NAVY,0,.5,.16)
def stone(p):
 """Concrete that has stood in the rain: streaks from the top, moss at the foot."""
 z=p[2];c=mix(CONCRETE,'d8dcd2',.5*noise3(p,.6));n=noise3((p[0]*1.4+3,p[1]*1.4,z*.12),1.7);c=mix(c,'6d7f86',.5*step(.55,.85,n)*step(3.,11.,z));c=mix(c,'6b8a52',.6*step(1.5,-.2,z+1.4*(noise3(p,1.3)-.5)));return c

# ---- What stops the car: two concrete posts and the gate
def solid():
 co,en=Batch(1),Batch(2)
 for s in (-1,1):
  x=s*MID;L=[(-4.,1.3),(-.3,1.3),(.3,1.3),(.9,1.3),(1.15,1.18),(3.5,1.16),(6.,1.13),(8.6,1.11),(10.4,1.1),(11.6,1.12),(11.95,1.66),(12.1,1.7),(12.75,1.7),(12.9,1.6)];e=.16
  P=[(x+i*(q if k else q-e),j*(q-e if k else q),z) for z,q in L for i,j,k in ((-1,-1,1),(-1,-1,0),(1,-1,0),(1,-1,1),(1,1,1),(1,1,0),(-1,1,0),(-1,1,1))];n=len(L)
  co.add(P,[[8*r+i,8*r+(i+1)%8,8*r+8+(i+1)%8,8*r+8+i] for r in range(n-1) for i in range(8)]+[[8*n-8+i for i in range(8)],[7-i for i in range(8)]],stone,False,None,.012)
  for z in (2.3,5.2,8.1):                                                # painted bands like the kerbs of the dam's road
   for j,q in enumerate((-.45,.45)):en.box((x,0,z+q),(2.6,2.6,.88),orange if j else cream,None,.05)
 en.box((0,0,(LOW+HIGH)/2),(32.9,.9,HIGH-LOW),steel,None,.08);en.box((0,-.1,LOW+.16),(33.,1.3,.3),orange,None,.06);en.box((0,-.1,HIGH-.16),(33.,1.3,.3),orange,None,.06)
 en.box((0,0,15.),(34.6,1.9,.6),cream,None,.08)                         # the walkway on top
 return {'concrete':co,'enamel':en}

# ---- Only to look at
def gate(b,r,lamp):
 F=face((0,-.46,(LOW+HIGH)/2),X,Z);h=(HIGH-LOW)/2-.34;b.sheet(lambda u,v:F@V((u,v,.02)),np.linspace(-16.1,16.1,25 if level()<2 else 7),[-h,0,h],FIELD)
 q=2*h/4
 for s in (-1,1):                                                       # a chequered field on both sides of the word
  for i in range(4 if level()<3 else 2):
   for j in range(4 if level()<3 else 2):
    k=1 if level()<3 else 2;x=s*(15.9-q*k*(i+.5));y=-h+q*k*(j+.5)
    if (i+j)%2:quad(b,F,x-q*k/2,x+q*k/2,y-q*k/2,y+q*k/2,.05,'fff6e2')
 words(b,flat(F),'FINISH',23.,3.05,GOLD,0,0,.42 if level()<2 else .1,True,.006,edge=dark(CORAL,.1))
 K=face((0,.46,(LOW+HIGH)/2),-X,Z)                                      # the back: ribs, and a word to those who drive the wrong way
 for i in range(-5,6) if level()<3 else ():
  if abs(i)>3:b.box((i*3.05,.62,(LOW+HIGH)/2),(.3,.34,HIGH-LOW-.5),orange,None,.04)
 quad(b,K,-10.4,10.4,-1.25,1.25,.03,'fff1d8');words(b,flat(K),'BACK SO SOON?',18.6,1.75,CORAL,0,0,.09 if level()<2 else .05,level()==0,.008)
 if level()<2:
  for s in (-1,1):
   for k in range(9 if level()==0 else 5):lamp.egg((s*16.15,-.82,LOW+.45+3.2*k/(8 if level()==0 else 4)),(.12,.1,.12),7,4,'ffd98a')
 for s in (-1,1):                                                       # what pulled it up: a winch on each post
  r.box((s*MID,0,13.4),(1.5,1.7,1.),steel,None,.08);r.lathe([(.5,-.9),(.62,-.9),(.62,-.7),(.4,-.7),(.4,.7),(.62,.7),(.62,.9),(.5,.9)],14,[RUST,ORANGE,RUST],at(s*(MID-.1),0,14.35)@rot('X',90),False,(True,True))
  wheel(b,at(s*MID,-1.05,13.75)@rot('X',90),.62,CORAL,GOLD,.09)

def tub(b_,br_,w_):
 """The bathtub has been waiting in Redwater since 1911. This one doesn't have to wait."""
 b,br,w=Batch(30),Batch(31),Batch(32);z=0.;n=seg(26,8);O=[(1.0,.55,.42),(1.55,.78,.62),(1.95,.95,1.1),(2.12,1.05,1.62),(2.3,1.2,1.74),(2.3,1.2,1.86),(2.05,1.0,1.88)]
 if level()>1:O=[O[k] for k in (0,2,5,6)]
 P=[(a*cos(tau*i/n)*(1+.06*cos(tau*i/n)),c*sin(tau*i/n),z+h+.25*max(cos(tau*i/n),0)**3*(h/1.8)**2) for a,c,h in O for i in range(n)];b.add(P,[[r*n+i,r*n+(i+1)%n,r*n+n+(i+1)%n,r*n+n+i] for r in range(len(O)-1) for i in range(n)],[(GOLD,GOLD,light(GOLD,.12),light(GOLD,.4),light(GOLD,.5),light(GOLD,.3))[min(r,5)] for r in range(len(O)-1) for i in range(n)],True,None,.01)
 for sx in (-1,1):
  for sy in (-1,1):b.tube([(sx*1.1,sy*.5,z+.62),(sx*1.42,sy*.75,z+.4),(sx*1.4,sy*.78,z+.1)],[.2,.17,.13],7,light(BRASS,.2));b.egg((sx*1.42,sy*.82,z+.1),(.2,.24,.12),8,4,light(BRASS,.2))
 # foam, and water that runs over the rim, down the front and the back of the walkway
 q=Random(4);W='4fc6d6'
 w.add([(0,0,z+1.97)]+[(2.05*cos(tau*i/n),1.0*sin(tau*i/n),z+1.9+.22*max(cos(tau*i/n),0)**3) for i in range(n)],[[0,1+i,1+(i+1)%n] for i in range(n)],W,False,None,0,(0,0,0))
 for sy,x0,wd in ((-1,-1.5,.72),(-1,1.42,.8),(1,-.3,1.4)):
  path=[(.95,1.95),(1.16,2.0),(1.32,1.75),(1.3,1.1),(1.22,.35),(1.24,.1)]
  put=lambda u,v:(lambda k,t:V((x0+(u-.5)*wd*(1+.35*v)+.04*sin(9*u+7*v),sy*(path[k][0]*(1-t)+path[k+1][0]*t+.05*cos(9*u)),z+path[k][1]*(1-t)+path[k+1][1]*t)))(min(int(v*5),4),v*5-min(int(v*5),4))
  us=np.linspace(0,1,seg(7,3));vs=np.linspace(0,1,6);k=len(us);pts=[put(u,v) for v in vs for u in (us if sy<0 else us[::-1])]
  w.add(pts,[[j*k+k+i,j*k+k+i+1,j*k+i+1,j*k+i] for j in range(5) for i in range(k-1)],lambda p:mix(W,'e9fbff',.65*step(.35,.7,noise3((p[0]*2.4,p[1],p[2]*.25),1.8))+.4*step(z+.5,z,p[2])),True,None,0)
  if level()<2:
   for i in range(10 if level()==0 else 5):w.egg((x0+q.uniform(-.8,.8)*wd,sy*q.uniform(1.0,1.3),z+.1),(q.uniform(.12,.3),)*3,7,4,'f4fdff')
 if level()<3:
  for i in range(26 if level()==0 else 10):a=q.uniform(0,tau);R=q.uniform(.5,1);r_=q.uniform(.16,.36);w.egg((1.9*R*cos(a),.85*R*sin(a),z+2.0+.1*q.random()),(r_,r_,r_*.85),8,5,'f7feff')
 duck(b,at(-.35,-.1,z+1.72)@rot('Z',8)@Matrix.Scale(.95,4),6,None,True,0,38)
 br.tube([(1.75,.0,z+2.),(1.85,0,z+2.9),(1.6,0,z+3.25),(1.25,0,z+3.2),(1.12,0,z+2.95)],.13,8,light(BRASS,.2));w.tube([(1.12,0,z+3.),(1.1,0,z+2.0)],.1,6,'bdf0f6',None,True,False)
 if level()<2:wheel(b,at(1.95,-.1,z+2.75)@rot('X',90),.24,CORAL,GOLD,.05)
 T=at(0,-1.0,z+1.02)@rot('X',90+11);
 if level()<3:words(b,lambda u,v,d:V((u,-(1.0+.1*v-.09*(u/1.1)**2)-d,z+1.12+v)),'FULL',1.75,.62,NAVY,-.03,.05,.07,tol=.012)
 for q,o in ((b,b_),(br,br_),(w,w_)):k=len(o.v);o.v+=[at(0,-.05,15.3)@Matrix.Scale(1.32,4)@p for p in q.v];o.f+=[tuple(k+i for i in f) for f in q.f];o.c+=q.c;o.sm+=q.sm

def tops(b,lv):
 """Two little maples took root in the concrete, and autumn arrived."""
 for s,seed in ((-1,3),(1,8)):
  x=s*MID;t=Batch(seed);y=.55;P=[V((x+s*.35,y,12.8)),V((x+s*.55,y+.1,14.3)),V((x+s*.3,y+.05,15.8)),V((x+s*.5,y,17.2))];b.tube(P,[.24,.18,.15,.1],8,'7a4b35')
  if level()<3:b.tube([P[1]*.4+P[2]*.6,V((x-s*.6,y,16.7))],[.12,.07],6,'7a4b35',None,True,False)
  crown_(lv,(x+s*.35,y,17.5),1.45,seed,[AUTUMN[k] for k in ((0,2,1) if s<0 else (1,0,4))])
  drift(lv,lambda q,x=x:V((x+q.uniform(-1.5,1.5),q.uniform(-1.5,1.5),12.95)),26,seed)
 for s in (-1,1):drift(lv,lambda q,s=s:V((s*q.uniform(2.6,16),q.gauss(0,.35),15.34+.05*q.random())),44,20+s)
 # wild vine, red by now, on the right post
 q=Random(6);lv_n=(110,60,26,8)[level()]
 for i in range(lv_n):
  v=q.random();z=.4+8.8*v;side=q.random();u=.95-1.5*q.random()*(1-v*.55)+.1*sin(z*2);k=1.33 if z<1 else 1.36
  M=at(MID+u,-k,z)@rot('X',90+q.uniform(-25,5)) if side<.62 else at(MID+k,-u,z)@rot('Z',90)@rot('X',90+q.uniform(-25,5))
  leaf(lv,M@rot('Z',180+q.uniform(-50,50)),q.uniform(.5,.85)*(1,1.2,1.7,2.4)[level()],q.choice(('c93f2b','e2572b','a82e2b','f08a24')))

def flags(b,r):
 for s in (-1,1):
  a,e=V((s*(MID+1.2),-1.15,12.7)),V((s*(MID+2.6),-1.5,19.2));r.tube([a,e],[.13,.08],8,CREAM);b.egg(tuple(e),(.2,.2,.2),8,5,GOLD);d=(e-a).normalized();n=(3.6,2.7)
  put=lambda u,v:e-d*(.25+v*n[1])+V((s*u*n[0],-.42*sin(u*5+v*1.2)*u-.2*u,-.35*u*u+.12*sin(u*6)))
  if s<0:g=put;put=lambda u,v,g=g:g(1-u,v)
  cloth(b,put,(8,8,11,20)[level()],(6,6,8,14)[level()],lambda u,v:(NAVY,'fff6e2')[(int(u*(8,6,4,4)[level()])+int(v*(6,4,3,3)[level()]))%2])

def boards_(b,r):
 """What was LOST in Redwater."""
 for x in (-10.7,-6.3):r.tube([(x,-.3,15.2),(x,-.3,15.7)],.12,6,STEEL)
 M=at(-8.5,-.45,16.55)@rot('Y',-3)@rot('X',90);b.box((0,0,-.1),(6.4,2.2,.24),'c9b58e',M,.05);b.box((0,0,.05),(6.1,1.95,.08),'fff1d8',M,.02)
 if level()<3:words(b,flat(M@at(0,0,.09)),'FOUND IT!',5.2,1.15,CORAL,-.1,.0,.05,level()<2,.01)
 counter(b,None,face((8.5,-.45,16.55),X,Z),'999',6.4,2.5)
 for x in (6.3,10.7):r.tube([(x,-.3,15.2),(x,-.3,15.6)],.12,6,STEEL)
 for s,A,B_,c in ((-1,'WATER','THIS WAY',TEAL),(1,'TOWELS','SOLD OUT',CORAL)):
  P=face((s*MID,-1.34,3.75),X,Z)@rot('Z',2*s);b.box((0,0,.06),(2.3,1.36,.12),c,P,.03);f=flat(P@at(0,0,.12))
  if level()<3:words(b,f,A,1.95,.5,CREAM,0,.3,.02,tol=.012);words(b,f,B_,1.95,.36,YELLOW,0,-.32,.02,tol=.015)
  for u in (-1.02,1.02):bolt(b,P@at(u,.55,.12),.05,NIGHT)

def trim():
 b,r,br,lamp,w,lv=(Batch(k) for k in range(10,16));gate(b,r,lamp);tub(b,br,w);tops(b,lv);flags(b,r);boards_(b,r);return {'enamel':b,'rusty':r,'brass':br,'lamp':lamp,'river':w,'leaves':lv}
MODELS={'Race derby • FINISH':solid,'Finish • trim':trim}
if __name__=='__main__':save(FOLDER,'finish',MODELS,('Race derby • FINISH',))
