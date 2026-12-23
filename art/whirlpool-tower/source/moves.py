"""All of Gurgle's moves. pose(g, clip, seconds) gives the local matrix of every part that moves. g is what build.py leaves behind."""
from mathutils import Vector as V,Matrix,Quaternion
from math import *
import json
FPS=30;Z=V((0,0,1));SHO=V((3.55,.15,5.15))
def blend(u,v,k):
 'between two arm poses. The wrist travels in an arc around the shoulder, never through it'
 if len(u)<4:return tuple(x.lerp(y,k) for x,y in zip(u,v))
 arc=lambda a,b:a.normalized().slerp(b.normalized(),k,a.normalized().lerp(b.normalized(),k));a,b=u[0]-SHO,v[0]-SHO
 return (SHO+arc(a,b)*(a.length*(1-k)+b.length*k),)+tuple(arc(x,y) for x,y in zip(u[1:],v[1:]))
def K(t,keys):
 if t<=keys[0][0]:return keys[0][1]
 for (a,u),(b,v) in zip(keys,keys[1:]):
  if t<=b:k=(t-a)/(b-a);k=k*k*(3-2*k);return blend(u,v,k) if isinstance(u,tuple) else u*(1-k)+v*k
 return keys[-1][1]
A=lambda w,p,f,n:(V(w),V(p),V(f),V(n))      # wrist, elbow direction, fingers, palm, for the +X arm. The -X arm is mirrored
FORK=A((5.35,-1.9,5.85),(1,.5,-.6),(-.25,-1,0),(-1,.25,0));NAP=A((5.2,-3.15,6.4),(1,.4,-.5),(-.55,-.55,.35),(-.2,-.3,-1))
FORK2=A((5.6,-1.5,7.0),(1,.6,-.6),(-.25,-1,.05),(-1,.25,0));CIRC=lambda a:A((5.85+.6*cos(a),-2.0+.6*sin(a),6.8),(1,.5,-.7),(-.25+.12*cos(a),-1,.12*sin(a)),(-1,.25+.15*sin(a),0))
DAB1=A((3.2,-4.4,6.6),(1,-.6,-.9),(-.85,.45,.30),(-.1,.9,-.3));DAB2=A((2.9,-4.45,7.0),(1,-.6,-.9),(-.88,.42,.15),(-.1,.9,-.2));HIDE=A((2.85,-4.4,7.15),(1,-.6,-.9),(-.95,.28,.20),(0,1,0))
FLAG=A((5.3,-1.6,8.9),(1,.3,-.4),(0,-.1,1),(-.2,-1,0));FLAG2=A((6.1,-1.6,8.4),(1,.3,-.4),(.45,-.1,1),(-.2,-1,0));LIMP=A((6.2,-1.3,3.9),(1,-.3,0),(.1,-.2,-1),(-1,0,0));LIMPF=A((6.3,-1.6,4.2),(1,-.3,0),(-.25,-1,-.35),(-1,.25,0));HAIL=A((6.4,-2.3,7.8),(1,.4,-.5),(-.2,-1,.2),(-1,.2,0))
# lid: + is shut (17), - is open. All other angles in degrees too
base=lambda **k:dict(dict(tilt=0,roll=0,turn=0,lid=0,seat=0,tongue=0,look=(0,0),eye=(0,0),brow=((0,0),(0,0)),mono=0,crown=(0,0),L=NAP,R=FORK,lever=0,chain=0,grid=0,kick=0),**k)
S=lambda t,T,a=1,p=0:a*sin(tau*t/T+p)
wig=lambda t,a,b,T,p=0:blend(a,b,.5+.5*sin(tau*t/T+p))
blink=lambda t,at:75*max(0,1-abs(t-at)/.10)
def idle(t):                                   # 6 s
 x=K(t,[(0,0),(1.0,0),(1.2,20),(2.2,20),(2.4,-22),(3.4,-22),(3.6,0),(6,0)]);b=blink(t,.6)+blink(t,2.3)+blink(t,5.2);u=K(t,[(3.6,0),(3.9,1),(4.7,1),(5.0,0)])
 return base(roll=S(t,3,.7),lid=S(t,3,1.6)+5*u,look=(x,-3-6*u),eye=(b+8*u,b-10*u),brow=((.05*u,0),(.22*u,-7*u)),L=wig(t,NAP,DAB1,6,-pi/2) if 0 else blend(NAP,DAB1,.05+.05*sin(tau*t/3)),R=blend(FORK,FORK2,.12+.12*sin(tau*t/3+1)),tongue=S(t,3,2),chain=0,kick=S(t,.6,14))
def laugh(t):                                  # 1.2 s, three claps
 c=abs(sin(tau*t/.8));return base(tilt=-2-1.5*c,lid=9-31*c,seat=-3*c,eye=(34+6*c,34+6*c),brow=((.12+.08*c,-6),(.2+.08*c,-10)),crown=(.22*c,S(t,.4,5)),R=blend(FORK,FORK2,.4+.35*c),L=blend(NAP,HAIL,.15+.12*c),tongue=10*c,look=(0,-6),grid=-10*c,kick=S(t,.4,18))
def flush(t):                                  # 1.4 s. The whirlpool opens at 0.45 s
 p=K(t,[(0,0),(.15,0),(.42,1),(.62,1),(.95,-.06),(1.15,0)]);sh=S(t,.09,1)*(1 if .42<t<1.0 else 0)
 return base(tilt=K(t,[(0,0),(.35,-4),(.55,3),(.9,-1),(1.4,0)]),roll=.6*sh,lever=28*p,chain=p,lid=K(t,[(0,0),(.35,-12),(.55,15),(.75,-22),(1.05,-14),(1.4,0)]),tongue=K(t,[(0,0),(.6,0),(.8,14),(1.4,0)]),eye=(K(t,[(0,0),(.35,-20),(.55,40),(.8,-18),(1.4,0)]),)*2,brow=((.1,-6),(.2,-8)),look=(K(t,[(0,0),(.2,16),(.4,16),(.6,0)]),K(t,[(0,0),(.7,-12),(1.0,-12),(1.4,0)])),crown=(K(t,[(.4,0),(.62,.5),(.85,0)]),K(t,[(.4,0),(.6,9),(.85,0)])),grid=K(t,[(0,0),(.35,-10),(.55,0),(.75,-12),(1.4,0)]),R=K(t,[(0,FORK),(.6,FORK2),(1.4,FORK)]),kick=S(t,.35,20))
def dab(t):                                    # 2 s
 a=K(t,[(0,NAP),(.42,DAB1),(.62,DAB2),(.82,DAB1),(1.02,DAB2),(1.22,DAB1),(2,NAP)]);k=K(t,[(0,0),(.3,1),(1.35,1),(1.8,0)])
 return base(tilt=1.5*k,lid=14*k,L=a,eye=(48*k,44*k),brow=((.14*k,-5*k),(.24*k,-8*k)),look=(0,0),roll=-1.5*k,crown=(0,3*k),kick=S(t,.5,12))
def chew(t):                                   # 0.8 s loop, mouth closed of course
 c=sin(tau*t/.4);return base(lid=14+2.5*c,seat=-2.5-2.5*c,roll=S(t,.8,1.4),eye=(40,34),brow=((.06+.05*c,-3),(.16+.05*c,-6)),crown=(.04*(1+c),S(t,.8,3)),grid=-5-5*c,look=(S(t,.8,8),0),kick=S(t,.4,30))
def swallow(t):                                # 1.1 s
 return base(tilt=K(t,[(0,0),(.3,-7),(.55,-7),(.75,3),(1.1,0)]),lid=K(t,[(0,14),(.6,17),(.8,8),(1.1,0)]),seat=K(t,[(0,0),(.3,-6),(.6,0)]),eye=(K(t,[(0,30),(.4,60),(.62,60),(.8,-12),(1.1,0)]),)*2,brow=((K(t,[(0,0),(.5,.2),(1.1,0)]),0),(K(t,[(0,0),(.5,.28),(1.1,0)]),-4)),crown=(K(t,[(.5,0),(.68,.6),(.9,0)]),K(t,[(.5,0),(.68,-10),(.9,0)])),kick=S(t,.3,34)*(1-min(1,t/.6)))
def burp(t):                                   # 1.8 s, very sorry
 q=1 if .32<t<.62 else 0;return base(tilt=K(t,[(0,0),(.25,-3),(.36,3),(.7,0)]),roll=S(t,.07,.5)*q,lid=K(t,[(0,14),(.28,17),(.34,-4),(.6,2),(.72,17),(1.5,15),(1.8,0)]),seat=0,eye=(K(t,[(0,0),(.28,40),(.36,-34),(.8,-30),(1.0,20),(1.5,20),(1.8,0)]),)*2,brow=((K(t,[(0,0),(.36,.4),(.9,.1),(1.8,0)]),K(t,[(.7,0),(.9,16),(1.5,16),(1.8,0)])),(K(t,[(0,0),(.36,.4),(.9,.1),(1.8,0)]),K(t,[(.7,0),(.9,-16),(1.5,-16),(1.8,0)]))),look=(K(t,[(.8,0),(1.0,-24),(1.5,-24),(1.8,0)]),K(t,[(.8,0),(1.0,8),(1.5,8),(1.8,0)])),L=K(t,[(0,NAP),(.5,NAP),(.78,HIDE),(1.45,HIDE),(1.8,NAP)]),mono=K(t,[(.32,0),(.5,.5),(1.4,.5),(1.7,0)]),crown=(K(t,[(.3,0),(.42,.7),(.62,0)]),0),grid=K(t,[(0,0),(.34,-12),(.72,0)]))
def offended(t):                               # 2.4 s
 k=K(t,[(0,0),(.22,1),(1.9,1),(2.4,0)]);return base(tilt=-5*k,turn=24*k,lid=17*k,seat=-6*k,eye=(60*k,56*k),brow=((.26*k,-14*k),(.34*k,-18*k)),look=(0,0),roll=-2*k,R=K(t,[(0,FORK),(.3,FORK2),(1.9,FORK2),(2.4,FORK)]),L=K(t,[(0,NAP),(.3,HAIL),(1.8,HAIL),(2.4,NAP)]) if 0 else NAP,crown=(0,6*k),grid=0)
def stir(t):                                   # 1.6 s loop, clockwise like the whirlpool
 a=-tau*t/1.6;return base(R=CIRC(a),roll=1.6*cos(a),tilt=1.2*sin(a),lid=-3+3*sin(2*a),look=(14*cos(a),-8+6*sin(a)),eye=(-6,-10),brow=((.05,-4),(.18,-8)),tongue=6,crown=(0,4*cos(a)))
def gulp(t):                                   # 1.3 s, bites at 0.5 s
 return base(tilt=K(t,[(0,0),(.32,-8),(.5,9),(.75,4),(1.3,0)]),lid=K(t,[(0,0),(.32,-33),(.42,-33),(.5,17),(.95,14),(1.3,0)]),tongue=K(t,[(0,0),(.3,18),(.48,18),(.55,0)]),eye=(K(t,[(0,0),(.3,-36),(.48,-36),(.6,34),(1.0,30),(1.3,0)]),)*2,look=(0,-12),grid=K(t,[(0,0),(.32,-14),(.5,0)]),brow=((.1,8),(.15,-8)),crown=(K(t,[(.46,0),(.6,.7),(.85,0)]),0),L=K(t,[(0,NAP),(.35,HAIL),(.8,HAIL),(1.3,NAP)]),R=K(t,[(0,FORK),(.35,HAIL),(.8,FORK2),(1.3,FORK)]))
def royal(t):                                  # 2.6 s, the wave leaves at 1.0 s
 p=K(t,[(.3,0),(.5,1),(.62,0),(.8,1),(1.1,1),(1.5,0)]);c=abs(sin(tau*(t-1.1)/.8)) if t>1.1 else 0;e=1-max(0,(t-2.2)/.4)
 return base(tilt=K(t,[(0,0),(.7,-5),(1.0,5),(1.5,-2),(2.6,0)]),lever=28*p,chain=p,roll=S(t,.1,.8)*(1 if .8<t<1.6 else 0),lid=K(t,[(0,0),(.7,16),(1.0,-34),(1.4,-20)]) if t<1.4 else (-6-24*c)*e,eye=(K(t,[(0,0),(.7,30),(1.0,-38),(1.5,30),(2.2,30),(2.6,0)]),)*2,L=K(t,[(0,NAP),(.7,NAP),(1.0,HAIL),(2.1,HAIL),(2.6,NAP)]),R=K(t,[(0,FORK),(.7,FORK),(1.0,HAIL),(2.1,HAIL),(2.6,FORK)]),brow=((.2*e,-6),(.3*e,-8)),crown=(K(t,[(.9,0),(1.15,.9),(1.4,0)]),0),grid=-12*c*e,tongue=12*c*e)
def faint(t):                                  # 5 s. Stays down at the end
 f=wig(t,FLAG,FLAG2,.7);return base(tilt=K(t,[(0,0),(.25,-4),(1.2,-3),(1.9,4),(2.1,3),(5,3)]),roll=K(t,[(0,0),(1.0,3),(1.5,-4),(2.0,7),(2.2,6),(5,6)]),lid=K(t,[(0,0),(.18,-26),(1.2,-20),(1.75,17),(1.85,11),(1.95,17),(5,17)]),seat=0,tongue=0,eye=(K(t,[(0,0),(.18,-40),(1.2,-36),(1.7,62),(3.0,62),(3.12,-6),(3.7,-6),(3.8,62),(5,62)]),K(t,[(0,0),(.18,-40),(1.2,-36),(1.7,62),(5,62)])),look=(K(t,[(3.0,0),(3.2,18),(3.4,-16),(3.7,0)]),K(t,[(.4,0),(1.2,20),(1.8,0)])),brow=((.3 if t<1.5 else 0,18),(.3 if t<1.5 else 0,-18)),mono=K(t,[(.15,0),(.4,1),(5,1)]),crown=(K(t,[(.15,0),(.3,.8),(.5,0)]),K(t,[(1.6,0),(1.95,22),(5,22)])),
  L=K(t,[(0,NAP),(.3,HAIL),(1.4,HAIL),(1.95,LIMP),(2.3,LIMP),(2.75,f),(4.0,f),(4.5,LIMP),(5,LIMP)]),R=K(t,[(0,FORK),(.3,HAIL),(1.4,HAIL),(1.95,LIMPF),(5,LIMPF)]))
def revive(t):                                 # 1.3 s
 q=faint(5);z=base();k=K(t,[(0,0),(.7,1),(1.3,1)]);b=lambda x,y:x*(1-k)+y*k;d={n:b(q[n],z[n]) for n in('tilt','roll','mono')};d.update(L=blend(LIMP,NAP,k),R=blend(LIMPF,FORK,k),lid=K(t,[(0,17),(.35,-24),(.7,6),(1.3,0)]),eye=(K(t,[(0,62),(.35,-34),(1.3,0)]),)*2,crown=(K(t,[(.2,0),(.5,.8),(.8,0)]),b(22,0)),brow=((.2*(1-k),0),(.2*(1-k),0)));return base(**d)
def wopen(t):k=K(t,[(0,.04),(.45,1.08),(.62,.97),(.8,1)]);return dict(whirl=(k,k,K(t,[(0,.1),(.35,1.7),(.8,1)]),-pi*t))
def wswirl(t):return dict(whirl=(1,1,1,-pi*t))   # 2 s a turn, the same as the black hole drain
def wclose(t):k=K(t,[(0,1),(.75,.30),(1.0,.03)]);return dict(whirl=(k,k,K(t,[(0,1),(.6,1.3),(1,.05)]),-pi*t*2.2))
CLIPS={'Idle':(idle,6.,1,'Water turns, looks down on everybody, sniffs'),'Laugh':(laugh,.8,1,'The lid claps'),'Flush':(flush,1.4,0,'The chain pulls itself. Open the whirlpool at 0.45 s'),'Dab':(dab,2.,0,'Dabs his mouth with toilet paper. After every flush'),
'Chew':(chew,.8,1,'Chews with his mouth closed'),'Swallow':(swallow,1.1,0,'Gone, at 0.6 s'),'Burp':(burp,1.8,0,'One small burp at 0.34 s, then he is terribly sorry'),'Offended':(offended,2.4,0,'Shuts his mouth and turns away. When he gets hit'),
'Stir':(stir,1.6,1,'Stirs with the plunger. From Spin cycle 2 on, while you drift'),'Gulp':(gulp,1.3,0,'Swallows the strongest one. Bites at 0.5 s'),'RoyalFlush':(royal,2.6,0,'Pulls twice and laughs. The flush leaves at 1.0 s'),
'KnockedOut':(faint,5.,0,'Faints, peeks, waves the paper as a white flag and stays down'),'Revive':(revive,1.3,0,'Up again, starts where KnockedOut ends'),
'WhirlOpen':(wopen,.8,0,'The whirlpool opens, full size at 0.45 s'),'WhirlSwirl':(wswirl,2.,1,'One turn, clockwise from above'),'WhirlClose':(wclose,1.,0,'It runs dry')}
R3=lambda a,ax:Matrix.Rotation(radians(a),4,ax)
def pose(g,clip,t,phase=.18):
 f,T,loop,_=CLIPS[clip];P=g['P'];out={}
 w=lambda q:q%T if loop else max(0,min(q,T));q=f(w(t))
 if 'whirl' in q:
  x,y,z,a=q['whirl'];s=Matrix.Diagonal((x,y,z,1))
  for pre in('X_Whirl','X_Maelstrom'):out[pre+'_Water']=R3(degrees(a),'Z')@s;out[pre+'_Rim']=Matrix.Diagonal((x,y,min(1,z)*min(1,x*1.6),1));h=min(1,x*1.5);out[pre+'_Hole']=Matrix.Diagonal((h,h,h,1))
  return out,[],[]
 out['GU_Body']=R3(q['turn']*0,'Z')@R3(q['roll'],'Y')@R3(q['tilt'],'X')
 def head(q,suf):
  q=dict(q,lid=max(-20,q['lid']))
  N=(lambda n:'GU_'+n) if not suf else (lambda n:f'C3_{n}_{suf}');B=lambda n:P[N(n)].matrix_basis
  out[N('Lid')]=B('Lid')@R3(q['turn']*.45,'Z')@R3(q['lid'],'X');out[N('Seat')]=B('Seat')@R3(q['seat'],'X');out[N('Tongue')]=B('Tongue')@R3(-q['tongue']*.5,'X')
  for j,e in enumerate('LR'):
   dz,a=q['brow'][j];out[N('Upper_'+e)]=B('Upper_'+e)@R3(q['eye'][j],'X');out[N('Brow_'+e)]=B('Brow_'+e)@Matrix.Translation(Z*dz)@R3(a,'Y')
   E=B('Eye_'+e);m=Matrix.Translation(E.translation)@R3(q['look'][0],'Z')@R3(-q['look'][1],'X')@E.to_quaternion().to_matrix().to_4x4();out[N('Eye_'+e)]=m
  h,a=q['crown'];op=max(0,-q['lid'])/20      # crowns keep their balance when the head tips back
  out[N('Crown')]=B('Crown')@Matrix.Translation(V((0,-1.0*op,h-.30*op)))@R3(16*op,'X')@R3(a,'Y')
  if suf!='L':m=q['mono'];mo='GU_Monocle' if not suf else 'C3_Monocle_R';out[mo]=P[mo].matrix_basis@Matrix.Translation(V((.35*m,-.45*m,-2.1*m)))@R3(50*m,'Y')
  if not suf:out['P6_Crown']=P['P6_Crown'].matrix_basis@Matrix.Translation(V((0,-2.3*op,h*.7-.5*op)))@R3(20*op,'X')@R3(a*.6,'Y')
 head(q,'');head(f(w(t+(phase if loop else 0))),'L');head(f(w(t-(0 if loop else .10))) if loop or t<T-.001 else q,'R')
 for s,n,k in((-1,'L',q['L']),(1,'R',q['R'])):
  m=lambda v:V((v.x*s,v.y,v.z));u,fo,h=g['arm'](s,m(k[0]),m(k[1]),m(k[2]),m(k[3]));Y=g['WM']['GU_Yoke'].inverted();out['GU_Arm_'+n]=Y@u;out['GU_Fore_'+n]=u.inverted()@fo;out['GU_Hand_'+n]=fo.inverted()@h
 h=g['REST'][-1][2].to_quaternion();now=(g['WM']['GU_Yoke']@out['GU_Arm_L']@out['GU_Fore_L']@out['GU_Hand_L']).to_quaternion();b=P['GU_Paper'].matrix_basis   # the paper always hangs down
 out['GU_Paper']=Matrix.Translation(b.translation)@(now.inverted()@h@b.to_quaternion()).to_matrix().to_4x4()
 L,c=q['lever'],q['chain']
 for lv,ch,sg in(('GU_Lever','GU_Chain',1),('C3_Lever_L','C3_Chain_L',1),('C3_Lever_R','C3_Chain_R',1),('P6_Lever','P6_Chain',1)):
  out[lv]=P[lv].matrix_basis@R3(L,'Y');side=-1 if ch=='C3_Chain_L' else 1;out[ch]=Matrix.Translation(V((-.15*c*side,0,-.62*c)))@P[ch].matrix_basis
 out['P3_Grid']=P['P3_Grid'].matrix_basis@R3(q['grid'],'X');out['P3_Plug']=P['P3_Plug'].matrix_basis@R3(q['tilt']*2.2,'X');out['P4_Legs']=P['P4_Legs'].matrix_basis@R3(q['kick'],'X');k=1+.05*max(0,q['lid'])/17;out['P4_Cheeks']=P['P4_Cheeks'].matrix_basis@Matrix.Diagonal((k,k,k,1))
 return out,[],[]
def write(g,path,step=2):
 'moves.json for the game: place, turn (x y z w) and size of each moving part, 15 times a second, in Blender axes and metres'
 d=dict(fps=FPS/step,axes='Blender: Z up, front -Y, metres. rot is x y z w',clips={})
 for c,(f,T,loop,note) in CLIPS.items():
  n=round(T*FPS/step);fr=[pose(g,c,i*step/FPS if not loop or i<n else 0) for i in range(n+1)];parts={}
  for k in fr[0][0]:
   if k not in g['P']:continue
   L=[f_[0][k].decompose() for f_ in fr];qs=[]
   for _,q,_ in L:q=-q if qs and q.dot(qs[-1])<0 else q;qs.append(q)
   e=dict(rot=[[round(v,4) for v in(q.x,q.y,q.z,q.w)] for q in qs],loc=[[round(v,3) for v in l] for l,_,_ in L]);z=[[round(v,3) for v in s] for _,_,s in L]
   for x in('rot','loc'):
    if all(v==e[x][0] for v in e[x]):e[x]=e[x][:1]
   if any(abs(v-1)>.002 for s in z for v in s):e['size']=z
   parts[k]=e
  d['clips'][c]=dict(seconds=T,loop=bool(loop),about=note,parts=parts)
 json.dump(d,open(path,'w'),separators=(',',':'));return d
