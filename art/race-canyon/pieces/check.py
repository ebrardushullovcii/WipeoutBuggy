"""Measures the pieces: python check.py        Stops with an error if anything is off.

Names, origins, triangles, paint, front faces, a GLB there and back, the lighter versions, and the race's own rules: the free opening under both arches, the plain shapes'
outer size, nothing in the way of the last jump, and only the right names are solid."""
import os,sys,re
HERE=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path.insert(0,HERE)
import importlib.util as iu
s=iu.spec_from_file_location('pieces_check',os.path.join(HERE,'../../map-dam/pieces/check.py'));c=iu.module_from_spec(s);s.loader.exec_module(c);np=c.np;ok=c.ok
c.PIECES=HERE;c.MATERIALS|={'Redwater enamel','Redwater cedar','Redwater brass','Redwater stone','Lagoon • ripples','Ice • backlit','Pigment • canyon'}
SOLID=re.compile('trestle|quay|boathouse|tank|light|ship|derby')        # source/solids.py
def measure(file,models,below=(),hidden=[]):
 import bpy
 keep=c.ok
 def ok_(what,good,value=''):                                            # these two have their own rules here: single parts are open where they touch each other
  if not any(k in what for k in ('lighter versions','front faces','under 300 triangles')):keep(what,good,value)
 c.ok=ok_;S=c.run(file,file,models,hidden,below,origin=0);c.ok=keep;bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,file,file+'-lods.blend'));LOD={}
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
N={'Timber face 3':(10000,(80,28,27)),'Spillway • curtain 2':(1500,(52,7,17)),'River • spillway':(7500,(231,54,0)),'Spillway • weir':(10500,(74,24,31)),'Spillway • drains':(5000,(54,9,9)),'Spillway jury • trestle':(1100,(10,11,8.2)),'Spillway • jury':(6500,(9.5,10,6.5))}
S=measure('spillway',N)
for n in S:ok(n+': solid only if it should be',bool(SOLID.search(n.lower()))==('trestle' in n))
seen('spillway',S,flying);A=np.concatenate([points(*S[n]) for n in S]);x,y,z=A.T;path=np.interp(y,[-30,0,3.2,16.7,20,60],[-2.8,-.15,-.15,-6.85,-6.85,-17.6]);q=A[(abs(x)<30)&(y>-30)&(y<60)&(z>path)]
ok('nothing over the road, the lip, the gap or the landing, 30 m to each side',len(q)==0,'highest %.2f m at the lip, %.2f m at the far side'%tuple(z[(abs(x)<30)&(y>a)&(y<b)].max() for a,b in ((0,4),(14,21))))
# ---- track: the last plain spots
G='Dam derby • gate';BIG=[f'{n} {k+1}' for n,m in (('Slope rocks',8),('Hill grass',4),('Road edge',8)) for k in range(m)]
T={'Kick 4 • deck':(2400,(31,31,6)),'Kick 4 • trim':(1400,(31,31,6)),'Course sign':(4000,(10.2,1.6,10)),'Course sign.001':(3200,(9.6,1.6,9.6)),'PASS_Post':(150,(.29,.29,1.86)),G:(800,(3.1,27.1,35.5)),'Dam gate • winches':(3200,(3.4,27.8,5)),'LOCK • rising barrier':(560,(1.3,21.1,8.8)),'Dam sign':(500,(.4,17.1,2.7)),'Open Pipe • planks':(4600,(240,240,9)),**{n:(26000,(1600,1600,90)) for n in BIG}}
STOP=[f'Slope rocks {k+1}_Solid' for k in range(8)];S=measure('track',T,tuple(T),STOP)
import bpy;sys.path.insert(0,os.path.join(HERE,'../source'));import route as R;from scipy.spatial import cKDTree
with bpy.data.libraries.load(os.path.join(HERE,'../race-canyon.blend')) as (a,b):b.meshes=['Kick 4 • deck','PASS_Post',G,'Course sign','Open Pipe • boardwalk']
old={m.name.split('.0')[0]:np.array([v.co for v in m.vertices]) for m in b.meshes};deck=S['Kick 4 • deck'][0];d=lambda a,b:cKDTree(b).query(a)[0].max()
ok('Kick 4: the shape you drive on is the plain one',max(d(deck,old['Kick 4 • deck']),d(old['Kick 4 • deck'],deck))<1e-3)
def over(P,Q):e,i=cKDTree(Q[:,:2]).query(P[:,:2]);return P[:,2]-Q[i,2],e
U=np.linspace(-15,15,121);J=R.jumps[3][0];ramp=np.array([[*R.cross(a,u)[:2],R.ramp_z(3,a,u)] for a in np.linspace(J-20,J,81) for u in U],float);h=over(S['Kick 4 • trim'][0],ramp)[0];ok('Kick 4: nothing on it is higher than 15 cm',h.max()<.15,round(float(h.max()),3))
D=R.cutlen(1);plank=np.array([R.short(1,l,k*float(R.shortcut_width(1,l))) for l in np.arange(0,D,.5) for k in np.linspace(-1,1,61)],float);h=over(S['Open Pipe • planks'][0],plank)[0];ok('Open Pipe: the new planks lie 0 to 12 cm above the plain ones',h.min()>-.03 and h.max()<.12,(round(float(h.min()),3),round(float(h.max()),3)))
g=points(*S[G]);ok('the dam\'s gate: as big as the plain one, same opening',np.abs(np.r_[g.min(0)-old[G].min(0),g.max(0)-old[G].max(0)]).max()<.02 and abs(g[(g[:,2]<33.9)&(g[:,2]>0)][:,1]).min()>10.45,'opening %.2f m'%(2*abs(g[(g[:,2]<33.9)][:,1]).min()))
W,Hw=[],[]
for a in np.arange(0,R.L,1.):x,y,_=R.line(a);W.append((x,y,R.grade(a)));Hw.append(float(R.shoulder(a)))
for k in (0,1):
 for l in np.arange(0,R.cutlen(k),1.):W.append(R.short(k,l));Hw.append(float(R.shortcut_width(k,l)))
W,Hw=np.array(W,float),np.array(Hw);tree=cKDTree(W[:,:2])
for n in BIG+STOP:
 P=S[n][0];worst=99
 for p,near in zip(P,tree.query_ball_point(P[:,:2],26)):
  q=[i for i in near if -.6<p[2]-W[i,2]<9]
  if q:worst=min(worst,min(np.hypot(*(W[i,:2]-p[:2]))-Hw[i] for i in q))
 ok(n+': stays off the road and the shortcuts','edge' in n or worst>.8,'%.2f m from the shoulder'%worst)
for n in S:ok(n+': solid only if it should be',bool(SOLID.search(n.lower()))==(n==G))
rock=np.concatenate([points(*S[n]) for n in S if n[:4] in ('Slop','Hill') and n not in STOP]);on=cKDTree(rock);far=[]
with bpy.data.libraries.load(os.path.join(HERE,'../race-canyon.blend')) as (a,b):b.meshes=['Headlands • ground']
g=np.empty(len(b.meshes[0].vertices)*3,'f');b.meshes[0].vertices.foreach_get('co',g);g=g.reshape(-1,3);gx,gy=np.unique(g[:,0].round(3)),np.unique(g[:,1].round(3));H=g[:,2].reshape(len(gy),len(gx));from scipy.ndimage import map_coordinates
for n in STOP:q=points(*S[n],20000);q=q[q[:,2]>map_coordinates(H,[(q[:,1]-gy[0])/(gy[1]-gy[0]),(q[:,0]-gx[0])/(gx[1]-gx[0])],order=1)];d=on.query(q)[0];far.append(float(np.percentile(d,90)));ok(n+': stops a car where a rock is',far[-1]<.45,'90%% within %.2f m, %d triangles'%(far[-1],len(S[n][1])))
c.done()
