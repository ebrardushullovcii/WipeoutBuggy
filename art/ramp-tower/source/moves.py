"""All of Kicker's moves. Every key is the part's own position, rotation and scale inside its parent, so the game just sets them.
Used by save.py (writes moves.json) and by the pictures. Needs the parts that build.py made."""
from mathutils import Vector as V,Matrix,Quaternion,Euler
from math import *
FPS=20;REST={}
def setup(ns):globals().update({k:v for k,v in ns.items() if k in('P','POSE','UP','LOW','ik','SPR','KM','PSH','PULL','CARD','FT','K2T','PL','HS','HSH','NECK','HEAD','EY','KID0','KS','KSH','X','Y','Z','SH','mx','KD','eartip')})
rot=lambda x=0,y=0,z=0:Euler((radians(x),radians(y),radians(z))).to_quaternion()
BASE=dict(torso=(0,0,0),head=(0,0,0),jaw=0,lid=0,brow=0,ears=(0,0),tail=0,L=None,R=None,pl=(6,2.2,11.6),pr=(-4.6,.9,8.6),leg=(0,0,0),spr=1.,legr=(0,0,0),sprr=1.,pull=(0,0,0),nut=1.,snap=0.,kid=(0,0,0),kidz=0.,kidhead=(0,0,0),card=0.,palm=(0,0,0))
A=lambda *a:a
def eye(s,h=(13,0,-13)):                                      # in front of her eyes, wherever the head has turned
 p=V((.34,-1.62,14.95));n=NECK+HSH;return n+rot(*h)@(p-n)
def table():
 up=CARD+V((0,.05,-.25));no=(0,0,0)
 return {
 'idle':dict(loop=True,keys=[(0,{}),(.5,dict(torso=A(-1.5,0,0),head=A(2,0,3))),(.9,dict(jaw=5)),(1.05,dict(jaw=-3)),(1.2,dict(jaw=6)),(1.35,dict(jaw=-3)),(1.5,dict(torso=A(1.2,0,0),head=A(-1,0,-4),jaw=3,tail=4)),(2.2,dict(lid=0)),(2.28,dict(lid=1)),(2.4,dict(lid=0)),(3.,{})]),
 'shoot':dict(loop=False,events={'fire':.10,'coconut_back':.62},keys=[(0,{}),(.10,dict(snap=0,nut=1,kidhead=A(-4,0,0))),(.12,dict(snap=1,nut=0)),(.18,dict(kidhead=A(9,0,0),pull=A(8,0,-14),kid=A(4,0,0))),(.45,dict(pull=A(70,20,-20),kidhead=A(16,0,-10),snap=1)),(.60,dict(pull=A(74,20,-20),nut=0,snap=1)),(.62,dict(nut=1)),(.80,dict(pull=A(18,0,10),snap=.35)),(1.,{})]),
 'kick':dict(loop=False,tiers='Kickboxer 3 to 6. Before that the plain leg swings along',events={'hit':.34},keys=[(0,{}),(.22,dict(leg=A(8,4,12),spr=.62,torso=A(7,0,5),head=A(-6,0,-4),tail=-5)),(.34,dict(leg=A(-7,0,-9),spr=2.7,torso=A(-9,0,-6),head=A(6,0,4),jaw=12)),(.46,dict(leg=A(-7,0,-9),spr=2.55,torso=A(-9,0,-6),jaw=12)),(.66,dict(leg=A(2,0,-3),spr=.8)),(.8,dict(leg=A(-1,0,2),spr=1.2)),(.95,dict(spr=.92)),(1.1,{})]),
 'one_two':dict(loop=False,tiers='Kickboxer 4 to 6: she sits back on her tail and kicks with both feet',events={'hit_left':.34,'hit_right':.60},keys=[(0,{}),(.22,dict(leg=A(8,4,12),spr=.62,torso=A(7,0,5),sprr=.72)),(.34,dict(leg=A(-7,0,-9),spr=2.7,torso=A(-10,0,-4),jaw=12)),(.46,dict(legr=A(-34,0,0),sprr=.7,spr=2.2,leg=A(-7,0,-9),torso=A(-14,0,4))),(.60,dict(legr=A(-74,0,0),sprr=2.0,leg=A(0,0,-3),spr=.9,torso=A(-15,0,8),jaw=14)),(.72,dict(legr=A(-74,0,0),sprr=1.85,torso=A(-15,0,8))),(.98,dict(legr=A(-8,0,0),sprr=.8,torso=A(-3,0,0))),(1.08,dict(legr=no,sprr=1.,torso=A(5,0,0))),(1.18,dict(sprr=.82)),(1.4,{})]),
 'cover_eyes':dict(loop=False,events={'peek':1.55},keys=[(0,{}),(.12,dict(brow=.14,jaw=9)),(.38,dict(L=eye(1),pl=(5.4,-1.4,11.0),R=V((-3.3,-1.9,10.7)),pr=(-5,1,9),head=A(13,0,-12),lid=1,jaw=2,torso=A(5,0,3),ears=A(38,38),brow=.02)),(.70,dict(L=eye(1),pl=(5.4,-1.4,11.0),head=A(14,0,-16),lid=1)),(.9,dict(head=A(14,0,-9))),(1.1,dict(head=A(14,0,-16))),(1.4,dict(L=eye(1),pl=(5.4,-1.4,11.0),R=V((-3.3,-1.9,10.7)),pr=(-5,1,9),head=A(12,0,-12),lid=1,torso=A(5,0,3),ears=A(38,38))),(1.55,dict(L=eye(1)+V((.30,-.10,-.75)),pl=(5.4,-1.4,10.6),head=A(9,0,-8),lid=.25,brow=.16,ears=A(5,20))),(1.95,dict(L=eye(1)+V((.30,-.10,-.75)),pl=(5.4,-1.4,10.6),R=V((-3.3,-1.9,10.7)),pr=(-5,1,9),head=A(9,0,-8),lid=.25,brow=.16,torso=A(5,0,3))),(2.4,{})]),
 'score':dict(loop=False,events={'show_card':.22,'hide_card':2.1},keys=[(0,{}),(.2,dict(L=V((3.2,-2.0,10.7)),torso=A(3,0,0),card=0)),(.22,dict(card=.2)),(.48,dict(L=up+V((0,0,.18)),pl=(5.6,1.6,11.6),card=1,torso=A(-4,0,-2),head=A(-6,0,8),jaw=9,brow=.10,ears=A(-12,-12))),(.6,dict(L=up,pl=(5.6,1.6,11.6),card=1,torso=A(-3,0,-2),head=A(-4,0,8),jaw=3)),(1.2,dict(head=A(3,0,8),jaw=8)),(1.8,dict(L=up,pl=(5.6,1.6,11.6),card=1,head=A(-4,0,8),torso=A(-3,0,-2),brow=.10,ears=A(-12,-12))),(2.08,dict(L=V((3.2,-2.0,10.7)),card=.2)),(2.1,dict(card=0)),(2.4,{})]),
 'knocked_out':dict(loop=False,hold=True,keys=[(0,{}),(.15,dict(head=A(-16,0,10),lid=0,brow=.2,jaw=14,ears=A(-20,-20),torso=A(-7,0,0))),(.55,dict(torso=A(9,-9,0),head=A(16,-20,-8),lid=.8,ears=A(75,75),jaw=8,L=V((2.9,-1.6,8.9)),pl=(4.6,.6,10.6),R=V((-3.25,-1.7,10.35)),pr=(-4.6,1.6,10.2),kidz=-.25,tail=-3)),(.75,dict(torso=A(6,-7,0),head=A(12,-17,-6))),(1.,dict(torso=A(8,-9,0),head=A(18,-20,-8),lid=1,ears=A(82,82),jaw=11,brow=-.06,L=V((2.9,-1.6,8.9)),pl=(4.6,.6,10.6),R=V((-3.25,-1.7,10.35)),pr=(-4.6,1.6,10.2),kidz=-.75,kidhead=A(-24,0,0),tail=-3))])}
def channels(keys):
 "every channel gets a value at every key that names it, and at the first and last"
 out={}
 for ch,v0 in BASE.items():
  k=[(t,d[ch]) for t,d in keys if ch in d];first=keys[0][0];last=keys[-1]
  if not k:continue
  if k[0][0]>first:k=[(first,v0)]+k
  if ch not in last[1]:k.append((last[0],v0))
  out[ch]=k
 return out
def mix(a,b,t,r):
 a=r if a is None else a;b=r if b is None else b
 return a+(b-a)*t if not isinstance(a,(tuple,V)) else V(a).lerp(V(b),t)
def state(name,t):
 m=table()[name];S={}
 for ch,v0 in BASE.items():
  r=POSE['KK_'+ch][2] if ch in('L','R') else None;S[ch]=r if r is not None else v0
 for ch,k in channels(m['keys']).items():
  r=POSE['KK_'+ch][2] if ch in('L','R') else None
  if t<=k[0][0]:S[ch]=mix(k[0][1],k[0][1],0,r);continue
  if t>=k[-1][0]:S[ch]=mix(k[-1][1],k[-1][1],0,r);continue
  for (a,x),(b,y) in zip(k,k[1:]):
   if a<=t<=b:q=(t-a)/(b-a);S[ch]=mix(x,y,q*q*(3-2*q),r);break
 used=set(channels(m['keys']));return S,used
def arm(pre,n,target,pole,out):
 S,E,H=POSE[pre+n];E2=ik(S,target,UP,LOW,pole);d=(V(target)-E2).normalized();q1=(E-S).rotation_difference(E2-S);q2=(H-E).rotation_difference(d);out[pre+'UpArm_'+n]=(None,q1,None);out[pre+'Forearm_'+n]=(None,q1.inverted()@q2,None)
def pose(name,t):
 S,used=state(name,t);o={};loc=lambda n,d:REST[n]+V(d)
 if 'torso' in used:o['KK_Torso']=(None,rot(*S['torso']),None)
 if 'head' in used:o['KK_Head']=(None,rot(*S['head']),None)
 if 'jaw' in used:o['KK_Jaw']=(None,rot(S['jaw']),None)
 if 'lid' in used:
  for n in 'LR':o['KK_Lid_'+n]=(None,rot(68*S['lid']),None)
 if 'brow' in used:
  for n in 'LR':o['KK_Brow_'+n]=(loc('KK_Brow_'+n,(0,0,S['brow']*HS)),None,None)
 if 'ears' in used:
  for s,n,a in((1,'L',S['ears'][0]),(-1,'R',S['ears'][1])):o['KK_Ear_'+n]=(None,Quaternion((0,1,0),radians(s*a))@Quaternion((1,0,0),radians(a*.25)),None)
 if 'tail' in used:o['KK_Tail']=(None,rot(0,0,S['tail']),None)
 for n in 'LR':
  if n in used:
   pole=S['pl' if n=='L' else 'pr'];arm('KK_',n,S[n],pole,o)
   if n=='L':                                                # tier 3 and up: the left hand lets go of the hoop, the right one keeps holding it
    a=POSE['S3_L'][2];b=POSE['KK_L'][2];far=min(1,(V(S[n])-b).length/1.2);arm('S3_',n,a.lerp(V(S[n]),far),V((5.6,.9,9.)).lerp(V(pole),far),o)
 if 'leg' in used or 'spr' in used:
  o['KK_Leg_L']=(None,rot(S['leg'][2]*6,0,0) if S['leg'][2]<0 else rot(S['leg'][2]*.5),None);o['K3_Thigh_L']=(None,rot(*S['leg']),None);spring('K3_Spring_L',('K3_Shoe_L','K6_Boot'),S['spr'],o)
 if 'legr' in used or 'sprr' in used:o['K4_Thigh_R']=(None,rot(*S['legr']),None);spring('K4_Spring_R',('K4_Shoe_R',),S['sprr'],o)
 if 'kid' in used or 'kidz' in used:o['KK_Kid']=(loc('KK_Kid',(0,0,S['kidz'])),rot(*S['kid']),None)
 if 'kidhead' in used:o['KK_Kid_Head']=(None,rot(*S['kidhead']),None)
 if 'pull' in used:
  q=rot(*S['pull']);o['KK_Kid_Pull']=(None,q,None);sh=KM@PSH;hand=lambda p:sh+q@(p-sh);nut=KM@(PULL+V((0,-.13,0)))
  for n,rest in(('KK_Coconut',nut),('K2_Coconut',PL)):o[n]=(hand(rest)-V(P['KK_Kid']['pivot']),q,V((1,1,1))*max(.001,S['nut']))
  for s,n in((1,'L'),(-1,'R')):
   for part,a,e in(('KK_Kid_Band_'+n,KM@(FT(s)-Z*.06),KM@(PULL+V((s*.09,-.04,0)))),('K2_Band_'+n,K2T(s),PL+V((s*.20,-.02,0)))):
    free=a+V((-s*.25,-.35,-.75))*(1.6 if part[0:2]=='K2' else 1);end=hand(e).lerp(free,S['snap']);d=end-a;o[part]=(None,Z.rotation_difference(d.normalized()),V((1,1,d.length/P[part]['length'])))
 if 'card' in used:
  k=max(.001,S['card']);h=V(S['L']);o['KK_Card']=(REST['KK_Card']+(h-CARD-V((0,.05,-.25)))*min(1,1),rot(0,25*(1-k),0),V((k,k,k)))
 return o
def spring(part,shoes,k,o):
 L=P[part]['length'];o[part]=(None,None,V((1,1,k)));d=P[part].rotation_quaternion@Z
 for n in shoes:o[n]=(REST[n]+d*L*(k-1),None,None)
def rests():
 for n,o in P.items():REST[n]=o.location.copy();o.rotation_mode='QUATERNION'
def apply(m,name,t):
 "set a move on copies of the parts: m is a dict name -> object"
 for n,(l,q,s) in pose(name,t).items():
  if n in m:
   if l is not None:m[n].location=l
   if q is not None:m[n].rotation_mode='QUATERNION';m[n].rotation_quaternion=q
   if s is not None:m[n].scale=s
def export():
 out={}
 for name,m in table().items():
  T=m['keys'][-1][0];ts=sorted({round(i/FPS,3) for i in range(int(T*FPS)+1)}|{round(k[0],3) for k in m['keys']});parts={}
  for t in ts:
   for n,(l,q,s) in pose(name,t).items():
    p=parts.setdefault(n,{})
    if l is not None:p.setdefault('position',[]).append([t]+[round(x,4) for x in l])
    if q is not None:p.setdefault('rotation_wxyz',[]).append([t]+[round(x,5) for x in q])
    if s is not None:p.setdefault('scale',[]).append([t]+[round(x,4) for x in s])
  for p in parts.values():                                   # a channel that never changes needs one key
   for c,k in list(p.items()):
    if all(r[1:]==k[0][1:] for r in k):p[c]=k[:1]
  out[name]={**{k:v for k,v in m.items() if k!='keys'},'seconds':T,'parts':parts}
 return out
