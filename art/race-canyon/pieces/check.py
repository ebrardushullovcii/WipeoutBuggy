"""Measures the three pieces: python check.py        Stops with an error if anything is off.

Names, origins, triangles, paint, front faces, a GLB there and back, the lighter versions, and the race's own rules: the free opening under both arches, the plain shapes'
outer size, nothing in the way of the last jump, and only the right names are solid."""
import os,sys,re
HERE=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path.insert(0,HERE)
import importlib.util as iu
s=iu.spec_from_file_location('pieces_check',os.path.join(HERE,'../../map-dam/pieces/check.py'));c=iu.module_from_spec(s);s.loader.exec_module(c);np=c.np;ok=c.ok
c.PIECES=HERE;c.MATERIALS|={'Redwater enamel','Redwater cedar','Redwater brass','Redwater stone','Lagoon • ripples','Ice • backlit'}
SOLID=re.compile('trestle|quay|boathouse|tank|light|ship|derby')        # source/solids.py
def measure(file,models,below=()):
 import bpy
 keep=c.ok
 def ok_(what,good,value=''):                                            # these two have their own rules here: single parts are open where they touch each other
  if 'lighter versions' not in what and 'front faces' not in what:keep(what,good,value)
 c.ok=ok_;S=c.run(file,file,models,[],below,origin=0);c.ok=keep;bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,file,file+'-lods.blend'));LOD={}
 for n in models:
  k=[len(S[n][1])]+[len(c.shape(bpy.data.objects['%s_LOD%d'%(n,i)])[1]) for i in (1,2,3)];LOD[n]=k;ok(n+': every version is lighter, the last at most 1,200 triangles or an eighth',k[0]>=k[1]>=k[2]>=k[3] and k[3]<=max(1200,k[0]/8),k)
 return S
def points(P,T,n=60000):
 r=np.random.default_rng(3);U=P[T];a=np.linalg.norm(np.cross(U[:,1]-U[:,0],U[:,2]-U[:,0]),axis=1);i=r.choice(len(T),n,p=a/a.sum());k=r.random((n,2));k[k.sum(1)>1]=1-k[k.sum(1)>1];return np.r_[P,U[i,0]+(U[i,1]-U[i,0])*k[:,:1]+(U[i,2]-U[i,0])*k[:,1:]]
def seen(what,S,eyes,n=60000):
 """Share of looks from where a player can be that see the back of a face first. eyes(random, n) gives the places."""
 k=0;P=[];T=[];W=[]
 for name,(p,t) in S.items():P.append(p);T.append(t+k);k+=len(p);W+=[name]*len(t)
 P,T=np.vstack(P),np.vstack(T);t=c.tree(P,T);r=np.random.default_rng(1);E=eyes(r,n);Q=points(P,T,n)[len(P):];w=h=0;who={}
 for a,b in zip(E,Q[r.permutation(len(Q))]):
  v=c.V(b-a).normalized();q=t.ray_cast(c.V(a),v)
  if q[0] is not None:
   h+=1
   if q[1].dot(v)>1e-3:w+=1;e=(W[q[2]],tuple(round(x) for x in q[0]));who[e]=who.get(e,0)+1
 ok(what+': front faces look out',w/h<.01,'%.4f %s'%(w/h,sorted(who.items(),key=lambda e:-e[1])[:6]))
def around(r,n):a=r.uniform(0,2*np.pi,n);d=r.uniform(4,70,n);return np.c_[d*np.cos(a),d*np.sin(a),r.uniform(.5,16,n)]
def flying(r,n):return np.c_[r.uniform(-20,20,n),r.uniform(4,21,n),r.uniform(-7,9,n)]
def arch(name,trims,S):
 P=points(*S[name]);d=(P[:,0].min(),P[:,0].max(),P[:,2].min(),P[:,2].max());ok(name+': no wider than the plain arch, 38.4 m',max(-d[0],d[1])<=19.21,[round(q,2) for q in d]);ok(name+': goes down to 4 m under the road',abs(d[2]+4)<.01)
 A=np.concatenate([P]+[points(*S[t]) for t in trims]);q=A[(abs(A[:,0])<16.19)&(A[:,2]<10.49)];ok(name+': opening of 32.4 x 10.5 m is free',len(q)==0,'narrowest %.2f, lowest %.2f'%(2*abs(A[A[:,2]<10.49][:,0]).min(),A[abs(A[:,0])<16.19][:,2].min()))
 t=np.concatenate([points(*S[t]) for t in trims]);low=t[t[:,2]<3];b=P[(P[:,2]<3)&(P[:,2]>0)];ok(name+': nothing a car would miss sticks out more than 0.25 m below 3 m',np.all(abs(abs(low[:,0])-17.5)<1.56) and low[:,1].min()>b[:,1].min()-.25,round(low[:,1].min(),2))
S=measure('start-arch',{'Race derby • START':(4500,(37.8,3.1,18.8)),'Start arch • trim':(16000,(38,4.5,20.6)),**{'Start lamp %d'%k:(150,(1.6,.4,1.6)) for k in (1,2,3)}},('Race derby • START',));arch('Race derby • START',[k for k in S if 'START' not in k],S);seen('start arch',S,around)
S=measure('finish',{'Race derby • FINISH':(1500,(38.4,3.4,19.3)),'Finish • trim':(26000,(48,5.2,20.5))},('Race derby • FINISH',));arch('Race derby • FINISH',['Finish • trim'],S);seen('finish',S,around)
N={'Timber face 3':(10000,(80,28,27)),'Spillway • falls 2':(1500,(52,7,17)),'River • spillway':(7500,(231,54,0)),'Spillway • weir':(10500,(74,24,31)),'Spillway • drains':(5000,(54,9,9)),'Spillway jury • trestle':(1100,(10,11,8.2)),'Spillway • jury':(6500,(9.5,10,6.5))}
S=measure('spillway',N)
for n in S:ok(n+': solid only if it should be',bool(SOLID.search(n.lower()))==('trestle' in n))
seen('spillway',S,flying);A=np.concatenate([points(*S[n]) for n in S]);x,y,z=A.T;path=np.interp(y,[-30,0,3.2,22.7,26,60],[-2.8,-.15,-.15,-8.45,-8.45,-17.6]);q=A[(abs(x)<30)&(y>-30)&(y<60)&(z>path)]
ok('nothing over the road, the lip, the gap or the landing, 30 m to each side',len(q)==0,'highest %.2f m at the lip, %.2f m at the far side'%tuple(z[(abs(x)<30)&(y>a)&(y<b)].max() for a,b in ((0,4),(20,27))));c.done()
