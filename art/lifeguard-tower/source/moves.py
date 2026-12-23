"""Whistler's own moves. Every key is the part's own position, rotation and scale inside its parent, so the game just sets them.
Used by save.py (writes moves.json) and by the pictures. Needs the parts that build.py made."""
from mathutils import Vector as V,Matrix,Quaternion,Euler
from math import *
FPS=20;REST={}
def setup(ns):globals().update({k:v for k,v in ns.items() if k in('P','POSE','UP','LOW','ik','HP','HEAD','WP','girth','X','Y','Z','SEAT','mx','BAR','DB','E1','RA')})
rot=lambda x=0,y=0,z=0:Euler((radians(x),radians(y),radians(z))).to_quaternion()
A=lambda *a:a
BASE=dict(torso=(0,0,0),head=(0,0,0),lid=0,brow=0,puff=0.,cap=0.,mouth=0.,L=None,R=None,pl=(6.2,-.2,11.6),pr=(-4.2,-.6,8.0),ring=1.,lift=0.,flex=0.,tail=0.,squash=0.,arm1=(0,0,0),arm2=(0,0,0),board=0.)
def table():
 at=V((-5.35,-1.85,12.95))
 return {
 'idle':dict(loop=True,keys=[(0,{}),(.8,dict(head=A(0,0,22),torso=A(1,0,2))),(1.5,dict(head=A(0,0,24))),(2.3,dict(head=A(2,0,-24),torso=A(1,0,-2),tail=6)),(3.0,dict(head=A(2,0,-22))),(3.1,dict(lid=0)),(3.18,dict(lid=1)),(3.3,dict(lid=0)),(3.6,dict(squash=.012)),(4.,{})]),
 'whistle':dict(loop=False,events={'whistle_starts':.42,'whistle_ends':1.15},keys=[(0,{}),(.28,dict(mouth=1,head=A(-5,0,0),torso=A(-3,0,0),brow=.06)),(.40,dict(puff=.7,torso=A(-6,0,0),squash=.03,mouth=1)),(.46,dict(puff=1,cap=.45,brow=.22,torso=A(5,0,0),head=A(5,0,0),lid=0,mouth=1)),(.54,dict(puff=.86,cap=.20)),(.62,dict(puff=1,cap=.42)),(.70,dict(puff=.86,cap=.18)),(.78,dict(puff=1,cap=.40)),(.86,dict(puff=.86,cap=.16)),(.94,dict(puff=1,cap=.36)),(1.05,dict(puff=.9,cap=.14,mouth=1)),(1.15,dict(puff=.3,cap=0,brow=.10,squash=-.03,torso=A(3,0,0),mouth=1)),(1.45,dict(mouth=0,puff=0)),(1.7,{})]),
 'point':dict(loop=False,events={'point':.34},keys=[(0,{}),(.18,dict(R=V((-3.7,-1.5,13.2)),pr=(-5.0,-.3,9.0),torso=A(-4,0,-6),head=A(-5,0,-6),brow=.10)),(.34,dict(R=V((-4.05,-4.25,11.65)),pr=(-4.6,-.8,8.4),torso=A(7,0,8),head=A(8,0,10),brow=-.05,lid=.22)),(.5,dict(R=V((-4.05,-4.05,11.9)),pr=(-4.6,-.8,8.4),torso=A(6,0,8))),(.62,dict(R=V((-4.05,-4.25,11.6)))),(.76,dict(R=V((-4.05,-4.05,11.9)))),(.9,dict(R=V((-4.05,-4.25,11.65)),pr=(-4.6,-.8,8.4),torso=A(7,0,8),head=A(8,0,10),brow=-.05,lid=.22)),(1.3,{})]),
 'throw_ring':dict(loop=False,events={'throw':.36,'next_ring':.72},keys=[(0,{}),(.22,dict(L=V((5.25,.10,11.9)),pl=(5.6,-.9,9.5),torso=A(-3,0,14),head=A(-2,0,-8),ring=1)),(.36,dict(L=V((3.7,-4.15,11.9)),pl=(5.8,-.6,10.2),torso=A(6,0,-12),head=A(4,0,8),ring=1)),(.37,dict(ring=0)),(.50,dict(L=V((2.9,-4.1,10.7)),pl=(5.8,-.6,10.6),torso=A(7,0,-14))),(.70,dict(L=V((4.4,-1.0,9.0)),ring=0)),(.72,dict(ring=.2)),(.90,dict(ring=1)),(1.,{})]),
 'lift':dict(loop=True,tiers='Beach patrol 3 to 5',events={'throw':.55},keys=[(0,{}),(.45,dict(lift=1.,torso=A(3,0,0),brow=-.06,lid=.3,puff=.35,squash=.05)),(.55,dict(lift=1.02,torso=A(3,0,1))),(.85,dict(lift=-.12,torso=A(-3,0,0),brow=.14,puff=.8,lid=0,squash=-.04)),(1.05,dict(lift=.03,head=A(-4,0,0))),(1.35,dict(lift=0,puff=0,head=A(0,0,12))),(1.6,dict(head=A(0,0,-12))),(2.,{})]),
 'flex':dict(loop=True,tiers='Beach patrol 6',events={'throw':.9},keys=[(0,{}),(.35,dict(flex=1,torso=A(-4,0,-10),head=A(-3,0,-20),brow=.12)),(.5,dict(flex=.72,torso=A(-4,0,-10))),(.65,dict(flex=1.05,head=A(-3,0,-20))),(.9,dict(flex=1,torso=A(-4,0,-10),head=A(-3,0,-22))),(1.4,dict(flex=-.6,torso=A(-4,0,10),head=A(-3,0,20),brow=.12)),(1.55,dict(flex=-.4)),(1.7,dict(flex=-.65,torso=A(-4,0,10),head=A(-3,0,22))),(2.4,{})]),
 'pit_stop':dict(loop=False,tiers='Rescue 3 to 6',events={'fixed':.75},keys=[(0,{}),(.30,dict(arm1=A(0,0,-40),arm2=A(6,16,-46))),(.45,dict(arm1=A(0,6,-52),arm2=A(8,30,-62))),(.55,dict(arm2=A(8,16,-62))),(.65,dict(arm2=A(8,30,-62))),(.75,dict(arm1=A(0,6,-52),arm2=A(8,16,-62))),(1.2,{})]),
 'board_bounce':dict(loop=False,tiers='Beach patrol 4 and 5',keys=[(0,{}),(.10,dict(board=9)),(.24,dict(board=-6)),(.38,dict(board=4)),(.52,dict(board=-2.5)),(.70,dict(board=1)),(.9,{})]),
 'knocked_out':dict(loop=False,hold=True,keys=[(0,{}),(.14,dict(torso=A(-9,0,0),head=A(-14,0,0),brow=.24,cap=.8,lid=0)),(.32,dict(cap=.1)),(.60,dict(torso=A(10,5,0),head=A(15,9,8),lid=.7,brow=-.02,L=V((3.55,-2.3,8.9)),pl=(5.0,-.4,10.4),R=V((-3.6,-2.2,8.9)),pr=(-5.0,-.4,10.4),squash=-.05,cap=0)),(.78,dict(torso=A(7,4,0),squash=.02)),(1.,dict(torso=A(9,5,0),head=A(18,11,10),lid=1,brow=-.05,L=V((3.55,-2.3,8.9)),pl=(5.0,-.4,10.4),R=V((-3.6,-2.2,8.9)),pr=(-5.0,-.4,10.4),squash=-.03,cap=0,tail=-8))])}
def channels(keys):
 "every channel gets a value at every key that names it, and at the first and last"
 out={}
 for ch,v0 in BASE.items():
  k=[(t,d[ch]) for t,d in keys if ch in d]
  if not k:continue
  if k[0][0]>keys[0][0]:k=[(keys[0][0],v0)]+k
  if ch not in keys[-1][1]:k.append((keys[-1][0],v0))
  out[ch]=k
 return out
def mix(a,b,t,r):
 a=r if a is None else a;b=r if b is None else b;return a+(b-a)*t if not isinstance(a,(tuple,V)) else V(a).lerp(V(b),t)
def state(name,t):
 S={};C=channels(table()[name]['keys'])
 for ch,v0 in BASE.items():
  r=POSE['LP_'+ch][2] if ch in('L','R') else None;S[ch]=r if r is not None else v0
  if ch in C:
   k=C[ch]
   if t<=k[0][0]:S[ch]=mix(k[0][1],k[0][1],0,r)
   elif t>=k[-1][0]:S[ch]=mix(k[-1][1],k[-1][1],0,r)
   else:
    for (a,x),(b,y) in zip(k,k[1:]):
     if a<=t<=b:q=(t-a)/(b-a);S[ch]=mix(x,y,q*q*(3-2*q),r);break
 return S,set(C)
def arm(pre,n,target,pole,out,k=1.):
 S,E,H=POSE[pre+n];l1,l2=(E-S).length,(H-E).length;E2=ik(S,target,l1,l2,pole);d=(V(target)-E2).normalized();q1=(E-S).rotation_difference(E2-S);q2=(H-E).rotation_difference(d);out[pre+'UpArm_'+n]=(None,q1,None);out[pre+'Flipper_'+n]=(None,q1.inverted()@q2,None)
def pose(name,t):
 S,used=state(name,t);o={}
 if 'torso' in used or 'squash' in used:k=S['squash'];o['LP_Torso']=(None,rot(*S['torso']),V((1-k*.6,1-k*.6,1+k)))
 if 'head' in used:o['LP_Head']=(None,rot(*S['head']),None)
 if 'lid' in used:
  for n in 'LR':o['LP_Lid_'+n]=(None,rot(66*S['lid']),None)
 if 'brow' in used:
  for n in 'LR':o['LP_Brow_'+n]=(REST['LP_Brow_'+n]+V((0,0,S['brow'])),None,None)
 if 'puff' in used:
  for n in 'LR':o['LP_Pad_'+n]=(None,None,V((1+.26*S['puff'],1+.16*S['puff'],1+.30*S['puff'])))
 if 'cap' in used:
  for n in('LP_Cap','P2_SwimCap'):o[n]=(REST[n]+V((0,.10*S['cap'],S['cap'])),rot(-9*S['cap']),None)
 if 'tail' in used:
  for s,n in((1,'L'),(-1,'R')):o['LP_Tail_'+n]=(None,rot(-S['tail'],0,s*S['tail']*.5),None)
 if 'mouth' in used:                                         # from his belly into his mouth and back, always on the cord
  m=S['mouth'];a=V(WP);b=HEAD+V((0,-2.30,-.98));p=a.lerp(b,m)+V((0,-1.1*sin(pi*m),0));q=rot(-82*m)
  for n in('LP_Whistle','P6_Whistle'):o[n]=(REST[n]+(p-a),q,None)
  for s,n in((1,'L'),(-1,'R')):c=V(P['LP_Cord_'+n]['pivot']);e=p+q@V((0,-.06,.60));d=e-c;o['LP_Cord_'+n]=(None,Z.rotation_difference(d.normalized()),V((1,1,d.length/P['LP_Cord_'+n]['length'])))
 for n in 'LR':
  if n in used:arm('LP_',n,S[n],S['pl' if n=='L' else 'pr'],o)
 if 'ring' in used:o['LP_Ring']=(None,None,V((1,1,1))*max(.001,S['ring']))
 if 'lift' in used:
  u=S['lift'];dz=-2.35*u;w=5*sin(t*22)*max(0,min(1,1-abs(u-.4)));o['P3_Barbell']=(REST['P3_Barbell']+V((0,-.75*u,dz)),rot(0,w*.35,0),None)
  for s,n in((1,'L'),(-1,'R')):h=POSE['P3_'+n][2];arm('P3_',n,h+V((s*.55*u,-.75*u,dz)),V((s*(7.5),-.6,12.6-1.5*u)),o)
 if 'flex' in used:
  f=S['flex'];r=max(0,f);l=max(0,-f)
  arm('P6_','R',POSE['P6_R'][2].lerp(V((-3.55,-1.7,14.75)),r).lerp(V((-5.6,-1.8,11.2)),l),V((-7,-1.2,10.2)),o);arm('P6_','L',POSE['P6_L'][2].lerp(V((3.55,-1.7,14.75)),l*1.3).lerp(V((5.9,-2.0,12.6)),r),V((7,-1.2,10.0)),o)
 if 'arm1' in used or 'arm2' in used:o['R3_Arm1']=(None,rot(*S['arm1']),None);o['R3_Arm2']=(None,rot(*S['arm2']),None)
 if 'board' in used:o['P4_Board']=(None,rot(0,S['board'],0),None)
 return o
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
  for p in parts.values():
   for c,k in list(p.items()):
    if all(r[1:]==k[0][1:] for r in k):p[c]=k[:1]
  out[name]={**{k:v for k,v in m.items() if k!='keys'},'seconds':T,'parts':parts}
 return out
