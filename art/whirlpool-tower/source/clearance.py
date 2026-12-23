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
    if i[0]=='C' and j[0]=='P' and (i,j) not in done_:
     done_.add((i,j));c=len(T[i].overlap(T[j]))
     if c:print(f'TOUCH {i} and {j}: {c} faces, first at {(a,s)}')
 print('mix pairs checked',len(done_))
if K=='moves':        # nothing may leave its place: these parts turn but never travel
 for clip,(f,T_,loop,_) in moves.CLIPS.items():
  if clip.startswith('Whirl'):continue
  for q in range(5):
   pz=moves.pose(g,clip,T_*q/4)[0]
   for n,m in pz.items():
    if n.split('_')[1] in('Lid','Seat','Tongue','Upper','Eye','Yoke','Lever','Grid','Legs') and (m.translation-P[n].matrix_basis.translation).length>.01:print('FAIL',clip,n,'left its place by',round((m.translation-P[n].matrix_basis.translation).length,2))
if K=='moves':        # arms, fork, plunger, paper, lid and crowns against what stands still or moves with him
 ARM=['GU_Fore_L','GU_Fore_R','GU_Hand_L','GU_Hand_R','GU_Fork','GU_Paper','C2_Plunger'];HEAD=['GU_Lid','GU_Crown','GU_Eye_L','GU_Eye_R','GU_Brow_L','GU_Brow_R','P6_Crown'];TWO=['C3_Lid_L','C3_Lid_R','C3_Crown_L','C3_Crown_R']
 STILL={'arm':['GU_Bowl','GU_Lid','GU_Seat','GU_Cistern','GU_Chain','C1_Dish','P3_C1_Lip','P1_Pipe','P2_Showers','P3_Drain','P4_Cheeks','P5_Pipes','P6_Throne','P6_Cards','P6_Chain'],'head':['GU_Cistern','GU_Chain','P2_Showers','P6_Throne','P6_Cards','P1_Pipe'],'two':['C3_Arch','C3_Plunger','C3_Cistern','C3_Chain_L','C3_Chain_R','C4_Fish','C5_Valve']}
 T0={};res={};one=set(sys.argv[-1].split(','))
 def together(a,b):return any(a in v and b in v for v in VIS)
 VIS=[set(visible(*m)) for m in mixes];MOVING={'GU_Lid','GU_Seat','GU_Chain','P6_Chain','P4_Cheeks','C3_Chain_L','C3_Chain_R'}
 for clip,(f,T_,loop,_) in moves.CLIPS.items():
  if clip.startswith('Whirl'):continue
  only=(lambda n:n!='GU_Fork') if clip=='Stir' else (lambda n:True)
  for q in range(0,round(T_*5)+1):
   t=q/5;W=worlds(moves.pose(g,clip,t)[0]);iv=W['GU_Body'].inverted();mv={}
   for grp,L in(('arm',ARM),('head',HEAD),('two',TWO)):
    for m in L:
     if not only(m):continue
     bt=None
     for n in STILL[grp]:
      if n==m or not together(m,n) or (n=='GU_Lid' and m in HEAD):continue
      if n in MOVING:key=(n,q);mv[key]=mv.get(key) or tree(n,iv@W[n]);tn=mv[key]
      else:T0[n]=T0.get(n) or tree(n,WM['GU_Body'].inverted()@WM[n]);tn=T0[n]
      bt=bt or tree(m,iv@W[m]);c=len(bt.overlap(tn))
      if c>res.get((clip,m,n),(0,0))[0]:res[clip,m,n]=(c,round(t,2))
 for (c,m,n),(k,t) in sorted(res.items(),key=lambda x:-x[1][0]):
  if k>14:print(f'CONTACT {c}: {m} in {n}, {k} faces at {t} s')
 print('moves checked',len(moves.CLIPS))
