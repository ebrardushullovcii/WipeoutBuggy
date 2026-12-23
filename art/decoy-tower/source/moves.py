"""All of Big Phony's moves. pose(g, clip, seconds, ...) gives the local matrix of every part that moves.
g is what build.py leaves behind. Directions: 0 = he falls to the front (-Y), 90 = toward +X."""
from mathutils import Vector as V,Matrix,Quaternion
from math import *
import json,os
FPS=30;BALL=3.8;Z=V((0,0,1))
SUPPORT=[(-2.75,-3.05),(2.75,-3.05),(-2.75,-2.1),(2.75,-2.1),(2.85,2.5),(-2.85,2.7),(2.55,3.95),(-2.55,3.95)]     # where the legs and planks touch the ground
def edge(phi):d=(sin(phi),-cos(phi));return max(x*d[0]+y*d[1] for x,y in SUPPORT)
def topple(tilt,phi,ball):
 'BP_Body relative to the ground for a tilt (degrees) toward phi (degrees). Never lifts off, never sinks in'
 a,p=radians(tilt),radians(phi)
 if a<0:a=-a;p+=pi
 d=V((sin(p),-cos(p),0));R=Matrix.Rotation(a,4,Z.cross(d))
 if ball:return Matrix.Translation(d*BALL*a+Z*BALL)@R@Matrix.Translation(-Z*BALL)
 q=d*edge(p);return Matrix.Translation(q)@R@Matrix.Translation(-q)
FLAT={False:84,True:87}
SHO=V((3.55,-.05,8.35))
def blend(u,v,k):
 'between two arm poses. The wrist travels in an arc around the shoulder, never through it'
 if len(u)<4:return tuple(x.lerp(y,k) for x,y in zip(u,v))
 arc=lambda a,b:a.normalized().slerp(b.normalized(),k,a.normalized().lerp(b.normalized(),k));a,b=u[0]-SHO,v[0]-SHO
 return (SHO+arc(a,b)*(a.length*(1-k)+b.length*k),)+tuple(arc(x,y) for x,y in zip(u[1:],v[1:]))
def K(t,keys,ease=True):
 'value at time t. keys: (time, value), a value is a number, a vector or a tuple of vectors'
 if t<=keys[0][0]:return keys[0][1]
 for (a,u),(b,v) in zip(keys,keys[1:]):
  if t<=b:
   k=(t-a)/(b-a);k=k*k*(3-2*k) if ease else k
   return blend(u,v,k) if isinstance(u,tuple) else u*(1-k)+v*k
 return keys[-1][1]
A=lambda w,p,f,n:(V(w),V(p),V(f),V(n))      # wrist, elbow direction, fingers, palm, for the +X arm
HIP=A((4.68,-1.35,4.9),(1,1,.2),(-.9,-.35,-.25),(-.3,.9,0));UP=A((5.75,-1.,10.05),(1,.1,-.9),(.22,-.1,1),(.05,-1,.1))
WAVE1=A((6.6,-1.,9.75),(1,.1,-.9),(.75,-.1,.8),(.05,-1,.1));WAVE2=A((5.5,-1.2,10.2),(1,.1,-.9),(-.42,-.1,1),(.05,-1,.1))
BROW=A((2.75,-4.35,10.45),(1,-.3,.55),(-1,-.12,.22),(0,-1,.35));REACH=A((6.3,-3.6,9.3),(.6,0,-1),(.35,-.75,.5),(0,-.2,1));REACH2=A((6.7,-3.0,10.2),(.6,0,-1),(.4,-.6,.8),(0,-.2,1))
HIGH=A((5.2,-.5,13.05),(1,0,.2),(.2,0,1),(0,-1,0));HIGH2=A((5.9,-1.2,12.6),(1,0,-.2),(.35,0,1),(0,-1,0));SPREAD=A((8.5,-.4,8.9),(0,.3,-1),(1,0,.1),(0,-1,0));LIMP=A((4.7,-.5,3.5),(1,.2,0),(.1,0,-1),(-1,0,0))
OUT=A((6.5,-3.0,11.0),(1,0,-.4),(.3,-.3,1),(0,-1,0));BACK=A((6.7,2.7,9.7),(1,.2,-.4),(.1,.5,1),(0,-1,.4));RELEASE=A((4.9,-4.1,10.2),(1,.2,-.3),(0,-.8,.7),(0,-.8,-.6));FOLLOW=A((3.5,-4.55,6.7),(1,.2,.2),(-.3,-.6,-.8),(-.2,.7,-.6))
HERO=A((4.95,-1.2,13.0),(1,0,-.1),(0,-.1,1),(-1,0,0));SHY=A((3.2,-4.3,7.4),(1,.1,-.5),(-.5,-.3,.9),(-.4,.8,.1));TUCK=A((5.5,-1.8,5.2),(1,.2,.1),(.2,-.5,-.8),(-1,0,0))
base=lambda **k:dict(dict(tilt=0,phi=None,loc=V((0,0,0)),turn=0,L=HIP,R=UP,look=(0,0),lid=(0,0),brow=((0,0),(0,0)),wow=0,duck=0,sign=0,sweat=0,punch=(0,0)),**k)
S=lambda t,f,a=1,p=0:a*sin(tau*(f*t)+p)
blink=lambda t,at:55*max(0,1-abs(t-at)/.09)
mix=blend
wiggle=lambda t,a,b,f,p=0:mix(a,b,.5+.5*sin(tau*f*t+p))
WORRY=((.18,24),(.18,-24));PROUD=((0,0),(.12,-4))
def idle(t):                                   # 6 s
 look=K(t,[(0,(V((0,0)),)),(1.1,(V((0,0)),)),(1.25,(V((22,-3)),)),(2.1,(V((22,-3)),)),(2.25,(V((-24,-3)),)),(3.2,(V((-24,-3)),)),(3.4,(V((0,0)),)),(6,(V((0,0)),))])[0]
 b=blink(t,.7)+blink(t,2.17)+blink(t,3.3)+blink(t,5.1);up=K(t,[(3.4,0),(3.7,1),(4.6,1),(4.9,0)])
 return base(tilt=S(t,1/3,1.1),phi=90,L=mix(HIP,TUCK,.08+.08*sin(tau*t/3)),R=wiggle(t,UP,WAVE2,1/3),look=tuple(look),lid=(b-8*up,b-14*up),brow=((.05*up,0),(.24*up,-8*up)),duck=S(t,2/3,4),sign=S(t,1/3,4,1))
def wave(t):                                   # 1.6 s
 return base(tilt=S(t,1/1.6,2.4),phi=90,R=wiggle(t,WAVE1,WAVE2,1/.8),L=HIP,look=(0,0),lid=(-14,-14),brow=((.12,-4),(.2,-6)),duck=S(t,1/.8,7),sign=S(t,1/1.6,6,1))
def throw(t):                                  # 1.3 s, lets go at 0.62 s
 a=K(t,[(0,UP),(.38,BACK),(.50,BACK),(.62,RELEASE),(.78,FOLLOW),(1.3,UP)]);l=K(t,[(0,HIP),(.4,REACH),(.62,TUCK),(1.3,HIP)])
 return base(tilt=K(t,[(0,0),(.42,-9),(.62,8),(.8,5),(1.3,0)]),phi=-15,R=a,L=l,turn=K(t,[(0,0),(.42,10),(.64,-12),(1.3,0)]),look=(0,-4),lid=(K(t,[(0,0),(.3,12),(.7,12),(1.0,-20),(1.3,0)]),)*2,brow=((-.12,-14),(-.06,14)),duck=S(t,1.5,8),sign=K(t,[(0,0),(.5,-10),(.8,14),(1.3,0)]))
def sweat(t):                                  # 1.2 s
 return base(tilt=S(t,5,1.1),phi=90,R=wiggle(t,SHY,mix(SHY,WAVE2,.18),5),L=wiggle(t,SHY,mix(SHY,WAVE2,.18),5,2),look=(S(t,1/.6,24),4),lid=(-34,-34),brow=WORRY,wow=1,duck=S(t,5,5),sign=S(t,2.5,7),sweat=.5+.5*((t*2.5)%1))
def fall(t,flat):                              # the tilt over time, shared by Topple and Land
 return K(t,[(0,0),(.22,-9),(.30,-9)]) if t<.30 else -9+(flat+9)*((t-.30)/.42)**2.2 if t<.72 else K(t,[(.72,flat),(.82,flat-9),(.93,flat),(1.0,flat-3),(1.07,flat),(1.95,flat),(2.02,flat+0),(2.36,-20),(2.62,13),(2.88,-7),(3.12,3),(3.4,0)])
def topple_(t,flat=84):                        # 3.4 s
 fl=wiggle(t,HIGH,HIGH2,4);fl2=wiggle(t,HIGH,HIGH2,4,2);a=K(t,[(0,UP),(.28,fl),(.70,fl),(.76,SPREAD),(2.0,SPREAD),(2.35,HIGH),(2.7,wiggle(t,WAVE1,WAVE2,2)),(3.4,UP)]);l=K(t,[(0,HIP),(.28,fl2),(.70,fl2),(.76,SPREAD),(2.0,SPREAD),(2.35,HIGH),(2.6,OUT),(2.95,HIP),(3.4,HIP)])
 w=1 if .2<t<1.2 or 1.95<t<2.35 else 0;d=K(t,[(0,0),(.25,-34),(.7,-38),(.74,50),(1.1,50),(1.3,-10),(2.0,0),(2.1,-34),(2.8,-12),(3.4,0)])
 return base(tilt=fall(t,flat),R=a,L=l,look=(K(t,[(1.2,0),(1.4,22),(1.7,-22),(1.9,0)]),0),lid=(d,d),brow=WORRY if t<1.25 else PROUD,wow=w,duck=K(t,[(0,0),(.3,14),(.72,-24),(1.1,4),(2.0,0),(2.3,22),(2.6,-15),(3.0,6),(3.4,0)]),sign=K(t,[(0,0),(.3,-12),(.6,30),(1.2,0),(2.2,-25),(2.6,18),(3.0,-6),(3.4,0)]))
def opera(t):                                  # 6 s. Stays down at the end
 r=K(t,[(0,UP),(.25,OUT),(.5,BROW),(4.0,BROW),(4.2,OUT),(4.4,HIGH2),(4.75,SPREAD),(5.15,HIGH2),(5.45,SPREAD),(6,SPREAD)])
 l=K(t,[(0,HIP),(.5,REACH),(1.4,REACH2),(2.2,REACH),(2.85,HIP),(3.3,HIP),(3.75,REACH2),(4.05,REACH),(4.4,HIGH),(4.75,SPREAD),(5.2,SPREAD),(6,SPREAD)])
 tl=K(t,[(0,0),(.9,-9),(1.8,8),(2.7,-10),(3.1,-5),(3.5,-7),(3.95,3)]) if t<3.95 else 3+(FLAT[False]-3)*((t-3.95)/.70)**2.1 if t<4.65 else K(t,[(4.65,84),(4.76,77),(4.88,84),(4.95,82),(5.02,84),(6,84)])
 lid=K(t,[(0,0),(.5,44),(2.85,44),(3.02,-12),(3.45,-12),(3.6,46),(4.1,-30),(4.6,-30),(4.7,55),(6,55)]);lk=K(t,[(2.8,0),(3.05,20),(3.25,-20),(3.45,0)])
 return base(tilt=tl,phi=90 if t<3.95 else 130,turn=0,R=r,L=l,look=(lk,0),lid=(lid,K(t,[(0,0),(.5,46),(3.6,46),(4.1,-30),(4.6,-30),(4.7,55),(6,55)])),brow=WORRY,wow=1 if .35<t<4.7 and not 2.85<t<3.5 else 0,duck=K(t,[(0,0),(1,6),(2,-6),(4,4),(4.7,-20),(5.1,0)]),sign=S(t,.55,9))
def revive(t):                                 # 1.4 s, from the end of KnockedOut
 q=topple_(t+2.0);return dict(q,phi=130)
def punch(t):                                  # 0.7 s, both boxing gloves, only from Stuntman 1 on
 k=lambda x:K(x,[(0,0),(.08,-.35),(.16,1),(.24,1),(.42,0)]);F1=A((5.6,-4.2,7.6),(1,.3,-.2),(0,-1,0),(0,0,-1))
 return base(tilt=K(t,[(0,0),(.1,-5),(.22,6),(.5,-4),(.7,0)]),phi=0,R=K(t,[(0,UP),(.1,F1),(.45,F1),(.7,UP)]),L=K(t,[(0,HIP),(.1,F1),(.6,F1),(.7,HIP)]),punch=(k(t-.18),k(t)),lid=(16,16),brow=((-.14,-16),(-.06,16)),duck=S(t,3,8))
def trophy(t):                                 # 1.2 s, arms and statue at Superstar 6
 return base(tilt=S(t,1/1.2,1.6),phi=90,lid=(-10,-10),brow=PROUD,trophy=abs(sin(tau*t/1.2)))
def launch(t):                                 # 2.6 s
 h=0 if t<1.35 else 46*((t-1.35)/1.25)**2.3;sh=(K(t,[(0,0),(.3,.25),(1.35,1)]) if t<1.35 else 1)
 return base(tilt=S(t,14,1.2*sh),phi=90,loc=V((.05*S(t,17,sh),0,h)),R=K(t,[(0,UP),(.4,BROW),(.8,BROW),(1.0,OUT),(1.15,HIGH2),(1.33,HERO),(2.6,HERO)]),L=HIP,look=(0,K(t,[(.9,0),(1.2,24),(2.6,24)])),lid=(K(t,[(0,0),(.5,-20),(1.2,10),(2.6,-10)]),)*2,brow=PROUD,wow=0,flame=1 if t>.45 else 0,smoke=1 if t>.45 else 0,duck=S(t,9,6*sh))
def dive(t):                                   # 0.6 s loop, face down
 return base(tilt=78+S(t,1/.6,3),phi=0,free=1,R=wiggle(t,SPREAD,HIGH2,1/.3),L=wiggle(t,SPREAD,HIGH2,1/.3,pi),lid=(-38,-38),brow=WORRY,wow=1,look=(0,-6),duck=S(t,1/.3,14))
def land(t):                                   # 2.7 s, starts with the impact on the X
 return dict(topple_(t+.72,FLAT[True]),phi=0)
def home(t):                                   # 3.2 s loop under the parachute
 a=S(t,1/3.2,9);return base(tilt=a,phi=90,hang=1,spent=1,R=wiggle(t,WAVE1,WAVE2,1/.8),L=HIP,lid=(-10+blink(t,1.3),-10+blink(t,1.3)),brow=((.1,-4),(.2,-6)),chute=1,duck=S(t,1/1.6,6),look=(S(t,1/3.2,12),-8))
def arrive(t):                                 # 1.6 s
 return base(tilt=K(t,[(0,0),(.22,13),(.52,-9),(.85,5),(1.15,-2),(1.6,0)]),phi=90,R=K(t,[(0,WAVE1),(.3,HIGH),(.8,WAVE2),(1.6,UP)]),L=K(t,[(0,HIP),(.3,SPREAD),(.9,HIP)]),lid=(K(t,[(0,-10),(.12,30),(.4,-20),(1.6,0)]),)*2,brow=PROUD,duck=K(t,[(0,0),(.2,18),(.5,-12),(.9,6),(1.6,0)]))
CLIPS={ # name: (function, seconds, loops, ball bottom?, what happens)
'Idle':(idle,6.,1,0,'Sways, looks whether you are watching, raises a brow'),'Wave':(wave,1.6,1,0,'Waves at surfers'),
'Throw':(throw,1.3,0,0,'Throws a tomato back. It leaves the +X hand at 0.62 s'),'Sweat':(sweat,1.2,1,0,'Somebody is poking him. Show BP_FX_Sweat'),
'Topple':(topple_,3.4,0,0,'Falls over, hits the ground at 0.72 s, bounces up from 1.95 s'),'KnockedOut':(opera,6.,0,0,'The opera death: hand on the forehead, one eye checks the audience, falls at 4.65 s and stays down'),
'Revive':(revive,1.4,0,0,'Up again, starts where KnockedOut ends'),'Punch':(punch,.7,0,0,'Both boxing gloves, hits at 0.16 s and 0.34 s. From Stuntman 1 on'),'Trophy':(trophy,1.2,1,0,'Pumps the gold statue. Superstar 6'),
'BlastLaunch':(launch,2.6,0,1,'Rattles, ignites at 0.45 s, leaves the pad at 1.35 s'),'BlastFall':(dive,.6,1,1,'Falls face first. The game moves him'),
'BlastLand':(land,2.68,0,1,'Impact on the X at 0 s, up again from 1.23 s'),'BlastHome':(home,3.2,1,1,'Hangs from the parachute and waves, the rocket is used up. Show it again when it is recharged. The game moves him'),'BlastArrive':(arrive,1.6,0,1,'Touches down and wobbles')}
SWAY=('Topple','KnockedOut','Revive','Sweat','Throw','Wave','Idle','Punch','Trophy')          # these work on legs and on the ball
def pose(g,clip,t,phi=0,ball=None,flat=None):
 f,T,loop,b,_=CLIPS[clip];t=t%T if loop else min(t,T);ball=bool(b) if ball is None else ball
 q=topple_(t,FLAT[ball]) if clip=='Topple' else f(t);W=g['WM'];P=g['P'];out={};SH=g['SH'];AL=g['AL']
 ph=q['phi'] if q['phi'] is not None else phi
 if q.get('free'):a=radians(q['tilt']);B=Matrix.Translation(Z*7)@Matrix.Rotation(a,4,'X')@Matrix.Translation(-Z*7)
 elif q.get('hang'):B=Matrix.Translation(Z*22)@Matrix.Rotation(radians(q['tilt']),4,'Y')@Matrix.Translation(-Z*22)
 else:B=topple(q['tilt'],ph,ball)
 out['BP_Body']=Matrix.Translation(q['loc'])@B@Matrix.Rotation(radians(q['turn']),4,'Z')
 local=lambda n,M,par:W[par].inverted()@M if par=='BP_Body' else par.inverted()@M
 for s,n,k,pn in((-1,'L',q['L'],q['punch'][0]),(1,'R',q['R'],q['punch'][1])):
  m=lambda v:V((v.x*s,v.y,v.z));u,fo,h=g['arm'](s,m(k[0]),m(k[1]),m(k[2]),m(k[3]));i=u.inverted()
  out['BP_Upper_'+n]=u;out['BP_Fore_'+n]=i@fo;out['BP_Hand_'+n]=fo.inverted()@h
  ln=1+1.5*pn;ax=-fo.col[2].xyz;out['S1_Spring_'+n]=i@fo@Matrix.Diagonal((1,1,ln,1));out['S1_Glove_'+n]=i@fo@Matrix.Translation(-Z*AL*ln)
  j=0 if s<0 else 1;E=P['BP_Eye_'+n].matrix_basis;out['BP_Eye_'+n]=Matrix.Translation(E.translation)@Matrix.Rotation(radians(q['look'][0]),4,'Z')@Matrix.Rotation(radians(-q['look'][1]),4,'X')@E.to_quaternion().to_matrix().to_4x4()
  out['BP_Lid_'+n]=P['BP_Lid_'+n].matrix_basis@Matrix.Rotation(radians(q['lid'][j]),4,'X');dz,a=q['brow'][j];out['BP_Brow_'+n]=Matrix.Translation(Z*dz)@P['BP_Brow_'+n].matrix_basis@Matrix.Rotation(radians(a),4,'Y')
 if 'trophy' in q:
  up=q['trophy']*.55;out['A6_Statue']=Matrix.Translation(Z*up)@P['A6_Statue'].matrix_basis
  for s,n in((-1,'L'),(1,'R')):
   u,fo,h=g['arm'](s,V((s*2.85,-.75,12.62+up)),V((s,-.1,.1)),V((-s*.35,-.1,.75)),V((-s*.7,-.1,1)));i=u.inverted();out['A6_Upper_'+n]=u;out['A6_Fore_'+n]=i@fo;out['A6_Hand_'+n]=fo.inverted()@h;out['A6_Spring_'+n]=i@fo;out['A6_Glove_'+n]=i@fo@Matrix.Translation(-Z*AL)
 out['BP_Duck']=P['BP_Duck'].matrix_basis@Matrix.Rotation(radians(q['duck']),4,'Y');out['BP_Sign']=P['BP_Sign'].matrix_basis@Matrix.Rotation(radians(q['sign']),4,'X')
 show,hide=[],[]
 if q['wow']:show.append('BP_Mouth_Wow');hide.append('BP_Mouth')
 if q.get('spent'):hide+=['S6_Rocket','S6_FX_Fuse']
 if q['sweat']:show.append('BP_FX_Sweat');k=q['sweat'];out['BP_FX_Sweat']=Matrix.Translation(Z*(9.6-1.2*k))
 for k,n in(('flame','S6_FX_Flame'),('smoke','S6_FX_Smoke'),('chute','X_Parachute')):
  if q.get(k):show.append(n)
 return out,show,hide
def write(g,path,step=2):
 'moves.json for the game: place, turn (x y z w) and size of each moving part, 15 times a second, in Blender axes and metres'
 d=dict(fps=FPS/step,axes='Blender: Z up, front -Y, metres. rot is x y z w',ball_radius=BALL,support=SUPPORT,flat=dict(legs=FLAT[False],ball=FLAT[True]),clips={})
 for c,(f,T,loop,ball,note) in CLIPS.items():
  n=round(T*FPS/step);fr=[pose(g,c,i*step/FPS if not loop or i<n else 0) for i in range(n+1)];parts={}
  for k in fr[0][0]:
   if k not in g['P']:continue
   L=[f_[0][k].decompose() for f_ in fr];qs=[]
   for _,q,_ in L:q=-q if qs and q.dot(qs[-1])<0 else q;qs.append(q)
   e=dict(rot=[[round(v,4) for v in(q.x,q.y,q.z,q.w)] for q in qs],loc=[[round(v,3) for v in l] for l,_,_ in L]);z=[round(s.z,3) for _,_,s in L]
   for x in('rot','loc'):
    if all(v==e[x][0] for v in e[x]):e[x]=e[x][:1]
   if any(abs(v-1)>.002 for v in z):e['stretch_z']=z
   parts[k]=e
  sw=lambda i,n_:[[round(j*step/FPS,2),int(n_ in fr[j][i])] for j in range(n+1) if j==0 or (n_ in fr[j][i])!=(n_ in fr[j-1][i])]
  d['clips'][c]=dict(seconds=T,loop=bool(loop),on_ball=bool(ball),about=note,parts=parts,show={n_:sw(1,n_) for n_ in sorted({x for f_ in fr for x in f_[1]})},hide={n_:sw(2,n_) for n_ in sorted({x for f_ in fr for x in f_[2]})})
  if c in('Topple','BlastLand'):d['clips'][c]['tilt']=[round(fall(i*step/FPS+(.72 if c=='BlastLand' else 0),FLAT[c=='BlastLand']),2) for i in range(n+1)]
 json.dump(d,open(path,'w'),separators=(',',':'));return d
