"""Do parts run through each other? blender -b --factory-startup -P clearance.py -- mix|moves|ground"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));K=sys.argv[-1]
from stage import *
import moves
import numpy as np
from mathutils.bvhtree import BVHTree as BV
from tiers import *
g=model();P=g['P'];WM=g['WM'];VC={n:np.array([v.co for v in o.data.vertices]) for n,o in P.items()};PO={n:[p.vertices[:] for p in o.data.polygons] for n,o in P.items()}
def pts(n,M):M=np.array(M);return VC[n]@M[:3,:3].T+M[:3,3]
def tree(n,M):return BV.FromPolygons([V(p) for p in pts(n,M)],PO[n])
def worlds(pz):
 W={}
 def w(n):
  if n not in W:o=P[n];m=pz.get(n,o.matrix_basis);W[n]=w(o.parent.name)@m if o.parent else m
  return W[n]
 for n in P:w(n)
 return W
mixes=[(a,s) for a in range(7) for s in range(7) if legal(a,s)];skip=lambda n:'_FX_' in n or n[0]=='X'
if K=='mix':          # new parts of one path against new parts of the other
 T={n:tree(n,WM[n]) for n in P if not skip(n)};done_=set()
 for a,s in mixes:
  v=[n for n in visible(a,s) if not skip(n)]
  for i in v:
   for j in v:
    if i[0]=='A' and j[0]=='S' and (i,j) not in done_:
     done_.add((i,j));c=len(T[i].overlap(T[j]))
     if c:print(f'TOUCH {i} and {j}: {c} faces, first at {(a,s)}')
 print('mix pairs checked',len(done_))
if K=='moves':        # arms against everything that is not an arm
 ARM=('BP_Fore_','BP_Hand_','S1_Glove_','S1_Spring_');res={};rest_={}
 for clip,(f,T_,loop,ball,_) in moves.CLIPS.items():
  if clip=='Trophy':continue
  s_=3 if ball else 0
  for q in range(0,round(T_*7.5)+1):
   t=q/7.5;pz,_,_=moves.pose(g,clip,t,0,bool(ball));W=worlds(pz);iv=W['BP_Body'].inverted();tr={}
   for n in P:
    if n.startswith(ARM):
     tr[n]=tree(n,iv@W[n])
   for n in('BP_Body','BP_Lifebuoy','S2_Helmet','A1_Lamp_L','A1_Lamp_R','A3_Star','A3_Cam_1','A3_Cam_2','A3_Cam_3','A3_Cam_4','A3_Booms','A3_Glasses','S6_Rocket','S6_Cape','S2_Mattress'):
    if n not in rest_:rest_[n]=tree(n,WM['BP_Body'].inverted()@WM[n])
    for m,b in tr.items():
     if m.startswith('S1') and n[0]=='A' and n[1]>'2' or ball and n[0]=='A' and n[1]>'2' or not m.startswith('S1') and n[0]=='S':continue
     if clip=='Punch' and not m.startswith('S1'):continue
     c=len(b.overlap(rest_[n]))
     if c>res.get((clip,m,n),(0,0))[0]:res[clip,m,n]=(c,round(t,2))
 for (c,m,n),(k,t) in sorted(res.items(),key=lambda x:-x[1][0]):
  if k>14:print(f'CONTACT {c}: {m} in {n}, {k} faces at {t} s')
 print('moves checked',len(moves.CLIPS))
if K=='ground':       # topple in 16 directions, on legs and on the ball: how deep does anything go
 core={False:['BP_Body','BP_Legs','BP_Props','BP_Lifebuoy','BP_Mouth','BP_Eye_L','BP_Brow_L','BP_Brow_R'],True:['BP_Body','S3_Ball','BP_Lifebuoy','S2_Helmet','BP_Mouth','BP_Brow_L','BP_Brow_R']}
 for ball in(False,True):
  C=np.concatenate([pts(n,WM[n]) for n in core[ball]]);worst=(0,);flat=[]
  for i in range(16):
   phi=i*22.5
   for tl in list(range(-20,86,5))+[moves.FLAT[ball]]:
    z=pts0=(C@np.array(moves.topple(tl,phi,ball))[:3,:3].T+np.array(moves.topple(tl,phi,ball))[:3,3])[:,2].min()
    if z<worst[0]:worst=(round(float(z),2),phi,tl)
   lo,hi=60,110
   for _ in range(12):
    m=(lo+hi)/2;M=np.array(moves.topple(m,phi,ball));z=(C@M[:3,:3].T+M[:3,3])[:,2].min();lo,hi=(m,hi) if z>-.3 else (lo,m)
   flat.append((phi,round(lo,1)))
  print('GROUND','ball' if ball else 'legs','deepest (m, direction, tilt)',worst,'lies flat at',flat)
