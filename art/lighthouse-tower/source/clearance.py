"""Moves every part through its whole range in all allowed mixes and reports what it touches. Also sizes and triangles. No Blender needed: python clearance.py [first letter of a sweep group]
Surfaces become points 7 cm apart, and two parts touch where they fill the same 9 cm cube. Contacts that are already there at rest are fine."""
import sys,math,json,os;import numpy as np;import look,tiers,moves
src=open(look.HERE+'/build.py',encoding='utf8').read().split("if 'save' in sys.argv")[0];ns={'__name__':'look','__file__':look.HERE+'/build.py'};exec(compile(src,'b','exec'),ns);P=ns['P'];CELL=.09;rng=np.random.default_rng(1)
def points(o):
 if not o.tris:return np.zeros((0,4))
 t=o.V[o.T];a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2;n=np.maximum(1,np.ceil(a/.0049)).astype(int);i=np.repeat(np.arange(len(t)),n);r=rng.random((len(i),2));f=r.sum(1)>1;r[f]=1-r[f];q=t[i];p=q[:,0]+r[:,:1]*(q[:,1]-q[:,0])+r[:,1:]*(q[:,2]-q[:,0]);k=np.unique(np.floor(p/.05).astype(int),axis=0,return_index=True)[1];return np.c_[p[k],np.ones(len(k))]
PT={n:points(o) for n,o in P.items()}
def cells(n):p=(PT[n]@P[n].world().T)[:,:3];k=np.floor(p/CELL).astype(np.int64)+500;return np.unique(k[:,0]*1000003+k[:,1]*1009+k[:,2])
def under(n):return [k for k,o in P.items() if (lambda q:any(q_ is P[n] for q_ in q))(chain(o))]
def chain(o):
 r=[]
 while o:r.append(o);o=o.parent
 return r
def rest(m):moves.pose(P,m,'rest');P['GL_Pitch'].rot=(0,0,0)
R=lambda a,b,s:list(np.arange(a,b+.01,s))
SW={ # group: part, axis, angles, what else is set first, mixes worth testing
'yaw':[('GL_Yaw','Z',R(0,345,15),{'GL_Pitch':(p,0,0)}) for p in(-10,0,15)],
'pitch':[('GL_Pitch','X',R(-10,15,5),{}),('GL_Crane','X',R(-4,6,2),{}),('GL_Vane','Z',R(0,330,30),{}),('GL_Eye','X',R(-28,28,7),{}),('GL_Eye','Z',R(-28,28,7),{})],
'lids':[(a+'_LidTop','X',R(-24,40,8),{}) for a in('GL','S4','S6')]+[(a+'_LidBottom','X',R(-22,17,3),{}) for a in('GL','S4','S6')]+[('GL_Brow_L','Y',R(-12,14,2),{}),('GL_Brow_R','Y',R(-14,12,2),{})],
'small':[('S3_Glass','X',R(-10,23,3),{'GL_Pitch':(p,0,0)}) for p in(0,15)]+[('S2_Flap_T','X',R(0,30,10),{}),('S2_Flap_B','X',R(-30,0,10),{}),('S2_Flap_L','Z',R(0,30,10),{}),('S2_Flap_R','Z',R(-30,0,10),{}),('S5_Eye','Z',R(0,330,30),{}),('S6_Flames','Y',R(-6,6,3),{}),('S6_SmallEye','Z',R(0,330,30),{}),('L4_Lamp_L','X',R(-12,12,4),{}),('L4_Lamp_R','X',R(-12,12,4),{}),('L6_Ring_A','Z',R(0,350,10),{}),('L6_Ring_B','Z',R(0,350,10),{}),('L6_Moons','Z',R(0,350,10),{})]}
def sweep(g):
 bad={}
 for part,ax,angs,pre in SW[g]:
  mine=set(under(part))
  for lf in sorted({tiers.lift(*m) for m in tiers.MIXES}):
   ms=[m for m in tiers.MIXES if tiers.lift(*m)==lf];vis=[set(tiers.visible(*m)) for m in ms];pairs={(a,b) for v in vis for a in v&mine for b in v-mine}
   if part not in P or not pairs:continue
   A={a for a,_ in pairs};Bs={b for _,b in pairs}
   def setup(ang):
    rest(ms[0])
    for k,r in pre.items():P[k].rot=r
    r=[0,0,0];r['XYZ'.index(ax)]=ang;P[part].rot=tuple(r)
   setup(0);base={b:cells(b) for b in Bs}
   for k in pre:P[k].rot=(0,0,0)
   P[part].rot=(0,0,0);r0={a:cells(a) for a in A};allb=np.unique(np.concatenate(list(base.values())))
   zero={(a,b):len(np.intersect1d(r0[a],base[b],assume_unique=True)) for a,b in pairs}
   for ang in angs:
    setup(ang)
    for a in A:
     c=cells(a)
     if not np.isin(c,allb,assume_unique=True).any():continue
     for a_,b in pairs:
      if a_==a:
       h=len(np.intersect1d(c,base[b],assume_unique=True))
       if h>zero[a,b]*1.5+6:
        k=(part,a,b);bad[k]=max(bad.get(k,(0,0,0)),(h,ang,zero[a,b]))
 for (p,a,b),(h,ang,z) in sorted(bad.items(),key=lambda q:-q[1][0]):print(f'CONTACT {p}: {a} meets {b}, {h} cells at {ang:.0f} deg (rest {z})')
 print(f'sweep {g}: {len(SW[g])} moves, {len(bad)} contacts')
def cross():
 n=0
 pairs={(a,b) for m in tiers.MIXES for v in[tiers.visible(*m)] for a in v for b in v if (a[0]=='S' and b[0]=='L') or (a=='L2_Flags' and b[0]=='L' and b!=a) or (a[:2]=='L1' and b[:2] in('L3','L4','L5')) or (a[:2]=='L3' and b[:2] in('L4','L5'))};L={}
 for a,b in sorted(pairs):
  ms=[m for m in tiers.MIXES if a in tiers.visible(*m) and b in tiers.visible(*m)];rest(ms[0]);h=len(np.intersect1d(cells(a),cells(b)))
  if h>3:n+=1;print('CROSS',a,b,h,ms[0])
 print('upgrade parts that touch each other at rest:',n)
def size():
 for m in tiers.MIXES:
  rest(m);p=np.concatenate([(PT[n]@P[n].world().T)[:,:3] for n in tiers.visible(*m)]);t=sum(P[n].tris for n in tiers.visible(*m));r=np.hypot(p[:,0],p[:,1]);low=np.abs(p[p[:,2]<6][:,:2]).max()
  if min(m)==0 or min(m)==2:print(f'S{m[0]} L{m[1]}  {t:6,} triangles  {p[:,2].max():5.1f} m high  reach {r.max():4.1f} m  half-width below 6 m {low:.2f}')
g=sys.argv[1] if len(sys.argv)>1 else ''
for k in SW:
 if g in('',k):sweep(k)
if g in('','size'):cross();size()
