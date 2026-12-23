"""Measure the Sand Ferry instead of trusting the pictures: slopes, steps, free deck, leaning sides, front faces, and a test car.

  blender -b --python-exit-code 1 -P pieces/sand-ferry/check.py          from art/map-redwater; needs numba and scipy for the car"""
import bpy,sys,os,numba,numpy as np                                      # numba first: the folder below has a file that it would take for one of its own
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(HERE,'..','..','..','map-coast','source')]
import faces,roam
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,'sand-ferry.blend'));bad=[]
def say(ok,*what):
 print('ok  ' if ok else 'BAD ',*what)
 if not ok:bad.append(what)
G={}
for o in bpy.data.objects:
 m=o.data;m.calc_loop_triangles();G[o.name]=(np.array([v.co[:] for v in m.vertices]),np.array([t.vertices[:] for t in m.loop_triangles]))
 say(o.matrix_world.is_identity and 'Dye' in m.color_attributes and not m.uv_layers and all(q.name in('Redwater enamel','Redwater cedar','Redwater brass') for q in m.materials),o.name,'| materials',[q.name for q in m.materials],'| size',np.round(np.ptp(G[o.name][0],0),2))
say(set(G)=={'Sand ferry','Sand ferry • trim'} and all(i.source=='VIEWER' for i in bpy.data.images) and not bpy.data.fonts,'names, no pictures, no fonts');n=sum(len(f) for _,f in G.values());say(n<=26500 and len(G['Sand ferry'][1])<=3000,'triangles up close',n,{k:len(f) for k,(_,f) in G.items()})
V,F=G['Sand ferry'];T=V[F];N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);N/=np.linalg.norm(N,axis=1)[:,None]+1e-12;tV,tF=G['Sand ferry • trim'];tT=tV[tF]
print('     width on the ground %.1f m; with everything that leans out %.1f m; highest point %.1f m'%(2*np.abs(V[np.abs(V[:,2])<.01,1]).max(),np.ptp(tV[:,1]),tV[:,2].max()))
# The deck: every solid face over the lane that looks up
def heights(T,x,y):
 """All heights at which the upright line through x, y meets a triangle."""
 a,b,c=T[:,0],T[:,1],T[:,2];k=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]);q=np.where(np.abs(k)<1e-9,1,k);p=((x-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(y-a[:,1]))/q;r=((b[:,0]-a[:,0])*(y-a[:,1])-(x-a[:,0])*(b[:,1]-a[:,1]))/q
 m=(np.abs(k)>1e-9)&(p>=-1e-7)&(r>=-1e-7)&(p+r<=1+1e-7);return (a[:,2]+p*(b[:,2]-a[:,2])+r*(c[:,2]-a[:,2]))[m]
xs=np.arange(-17.9,17.9,.05);ys=np.arange(-4.05,4.06,.45);Z=np.full((len(ys),len(xs)),np.nan);head=1e9;paint=0
for j,y in enumerate(ys):
 for i,x in enumerate(xs):
  h=heights(T,x,y);Z[j,i]=h.max()
  if np.ptp(h)>1e-4:head=min(head,np.ptp(h))
  if i%3==0:
   t=heights(tT,x,y)-Z[j,i]
   if len(t):paint=max(paint,t[t<.05].max(initial=0));head=min(head,t[t>=.05].min(initial=1e9))
print('     length on flat ground %.1f m'%np.ptp(xs[Z[0]>0]));d=np.degrees(np.arctan(np.abs(np.diff(Z,axis=1))/.05));say(d.max()<=20,'steepest slope of the deck %.1f degrees'%d.max());say(np.abs(np.diff(Z,axis=1)).max()<=np.tan(np.radians(20))*.05+1e-6,'no steps: height never changes by more than %.1f mm over 5 cm'%(1000*np.abs(np.diff(Z,axis=1)).max()))
say(np.ptp(Z,axis=0).max()<.001,'flat from side to side over %.1f m'%(np.ptp(ys)));say(4<=Z.max()<=5,'highest point of the deck %.2f m, flat part %.2f m'%(Z.max(),Z[0,np.argmin(np.abs(xs-2.5))]));say(head>100,'nothing above the lane, at any height | paint lies %.3f m above the deck'%paint)
# The hull's own sides, up to where the deck reaches out over the tracks, higher than a car on the ground, then the two towers that stand on it (bridge and funnel)
mid=T.mean(1);high=T[:,:,2].min(1)>2.5;tower=(mid[:,0]>-7.5)&(mid[:,0]<-1.4)&high&(np.abs(T[:,:,1]).min(1)>4.75);wall=(T[:,:,2].min(1)>-1.01)&~((N[:,2]<0)&(T[:,:,2].min(1)>2.8))&(np.abs(T[:,:,1]).min(1)>4.05)&(np.abs(N[:,1])>.75)&~tower;out=wall&(np.sign(N[:,1])==np.sign(mid[:,1]));inn=wall&~out
say(N[wall,2].min()>0,'sides lean outwards: outside by %.1f degrees or more, inside of the rail by %.1f degrees or more (%d faces)'%(np.degrees(np.arcsin(N[out,2].min())),np.degrees(np.arcsin(N[inn,2].min())),wall.sum()));say(np.abs(T[tower][:,:,1]).min()>4.6,'bridge and funnel keep %.2f m from the middle of the deck'%np.abs(T[tower][:,:,1]).min())
both=(np.vstack([V,tV]),np.vstack([F,tF+len(V)]))
for k,(v,f) in (('Sand ferry',(V,F)),('both together',both)):
 r={n:faces.seen(v,f,d,.04) for n,d in dict(above=(0,0,-1),south=(0,1,0),north=(0,-1,0),west=(1,0,0),east=(-1,0,0),sw=(1,1,-.6),se=(-1,1,-.6),nw=(1,-1,-.6),ne=(-1,-1,-.6)).items()};w=max(r,key=lambda q:r[q][0]);say(r[w][0]<(.0005 if k=='Sand ferry' else .003),k,'back faces seen first, worst of 9 directions: %.2f%% from'%(100*r[w][0]),w,'' if k=='Sand ferry' else '(hems of flags and parasol)')
 if r[w][0]>=.003:print('     around',np.round(np.unique(np.round(v[f[r[w][1]]].mean(1)/2),axis=0)*2,0).tolist()[:20])
# The coast's test car on flat ground, with only the solid mesh
g=np.arange(-120,121.);p='/tmp/sand-ferry.npz' if os.name!='nt' else os.path.join(os.environ['TEMP'],'sand-ferry.npz');np.savez(p,tri=T.astype('f4'),id=np.zeros(len(T),int),names=np.array(['Sand ferry']),gx=g,gy=g,H=np.zeros((241,241)),water=-50.);A=roam.args(roam.load(p));w=dict(soft=np.ones((1,1)),water=-50.)
def runs(S,v,t=6.):o=roam.batch(*A,np.array(S,float),v,t,w['soft'],w['water']);return o
pi=np.pi
for v in (8,12.5,16.7,21.,26.4):
 for name,x,a in (('in over the bow',45,pi),('in over the stern',-45,0.)):
  o=runs([(x,y,a) for y in np.linspace(-2.7,2.7,19)],v,60/v+1.5);say((o[:,0]==2).sum()==0,'%2.0f km/h %-18s stopped %d of 19 | longest jump %.1f m'%(v*3.6,name,(o[:,0]==2).sum(),o[:,7].max()))
for v in (16.7,21.):
 S=[(x0+s*60*np.cos(a)*-1,sy*60*np.sin(a)+y,np.arctan2(-sy*np.sin(a),s*np.cos(a))) for s in (-1,1) for sy in (-1,1) for x0 in np.linspace(-9,9,13) for y in (0,) for a in np.radians([8,14,20,28])];o=runs(S,v,7.);say((o[:,0]==2).mean()<=.03,'%2.0f km/h along the sides at 8 to 28 degrees: stopped %d of %d, slid along %d'%(v*3.6,(o[:,0]==2).sum(),len(S),(o[:,3]>0).sum()))
 S=[(s*-(17.3+45*np.cos(a)),y+45*np.sin(a)*q,np.arctan2(-q*np.sin(a),s*np.cos(a))) for s in (-1,1) for q in (-1,1) for y in np.linspace(-2.8,2.8,9) for a in np.radians([4,10,16,22])];o=runs(S,v,7.);say((o[:,0]==2).mean()<=.03,'%2.0f km/h up a ramp at an angle of 4 to 22 degrees: stopped %d of %d'%(v*3.6,(o[:,0]==2).sum(),len(S)))
# The same with about forty times as many runs, at five speeds, also steeper and next to the ramps
def many(name,S):
 k=[(runs(S,v,7.)[:,0]==2).sum() for v in (8.,12.5,16.7,21.,26.4)];say(sum(k)<=.02*5*len(S),'%s, 29 to 95 km/h: stopped %d of %d, %.1f%%, by speed'%(name,sum(k),5*len(S),20*sum(k)/len(S)),[int(q) for q in k])
many('along the sides at 4 to 30 degrees',[(x0-s*60*np.cos(a),sy*60*np.sin(a),np.arctan2(-sy*np.sin(a),s*np.cos(a))) for s in (-1,1) for sy in (-1,1) for x0 in np.linspace(-16,16,65) for a in np.radians(np.arange(4,31,2))])
many('up a ramp at 0 to 30 degrees',[(s*-(17.3+45*np.cos(a)),y+45*np.sin(a)*q,np.arctan2(-q*np.sin(a),s*np.cos(a))) for s in (-1,1) for q in (-1,1) for y in np.linspace(-3.4,3.4,35) for a in np.radians(np.arange(0,31,2))])
# The lighter trim for far away
bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,'sand-ferry-lods.blend'));m=bpy.data.objects['Sand ferry • trim_LOD1'].data;k=sum(len(q.vertices)-2 for q in m.polygons);say(len(bpy.data.objects)==1 and k<=10500 and 'Dye' in m.color_attributes and not bpy.data.fonts,'lighter trim',k)
print('CHECKED,',len(bad),'problems')
if bad:sys.exit(1)
