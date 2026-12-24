"""Does the finished look leave everything alone that a car can feel?     python look/check.py

Compares the plain race with the dressed one, point by point: the ground and where it is grass, everything solid, the markers, the trees' places, and where the moving things stand. Also looks for decoration that hangs into the road."""
import bpy,os,re,sys
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));RACE=os.path.dirname(HERE);sys.dont_write_bytecode=True;sys.path[:0]=[HERE,os.path.join(RACE,'source')]
import place,route as R
def coll(k):return next(c for c in bpy.context.scene.collection.children if c.name[:2]==k)
def shape(me):
 p=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',p);l=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',l);s=np.empty(len(me.polygons),'i');me.polygons.foreach_get('loop_start',s);return p.tobytes()+l.tobytes()+s.tobytes()
def grass(me):
 a=me.color_attributes.get('Kind') or me.color_attributes['Dye'];c=np.empty(len(a.data)*4,'f');a.data.foreach_get('color',c);c=c.reshape(-1,4);return (c[:,1]>c[:,0]*.95).tobytes()
def felt():
 """Everything that matters to a car, by name."""
 bpy.context.view_layer.update();o={}
 for k in ('01','04'):
  for q in coll(k).all_objects:o[k+' '+q.name]=(shape(q.data),tuple(np.array(q.matrix_world).round(4).ravel()),grass(q.data) if k=='01' else b'')
 for q in coll('07').all_objects:
  if re.search('trestle',q.data.name.lower()):o['07 '+q.name]=(shape(q.data),tuple(np.array(q.matrix_world).round(4).ravel()),b'')
 for q in coll('10').all_objects:o['10 '+q.name]=(b'',tuple(np.array(q.matrix_world).round(4).ravel()),str({k:v for k,v in q.items() if isinstance(v,(int,float,str))}))
 for k in ('05','09'):
  for q in coll(k).all_objects:
   if q.name[:5]!='WHIRL':o[k+' '+q.name]=(b'',tuple(np.array(q.matrix_world).round(4).ravel()),b'')     # the toys in the whirlpool are new
 return o
bad=0
def ok(what,good,more=''):
 global bad;bad+=not good;print('ok   ' if good else 'WRONG',what,more)
bpy.ops.wm.open_mainfile(filepath=os.path.join(RACE,'race-drain.blend'));a=felt();place.place();b=felt()
for k,name in (('01','ground, and where it is grass'),('04','solid things'),('07','trestles that stop cars'),('10','markers'),('05','trees stand where they stood'),('09','loads and the floating finish hang where they hung')):
 x={n:v for n,v in a.items() if n[:2]==k};y={n:v for n,v in b.items() if n[:2]==k};d=[n for n in set(x)|set(y) if x.get(n)!=y.get(n)];ok(name,not d,f'{len(x)} '+', '.join(sorted(d)[:6]))
D=[q for q in bpy.data.objects if q.type=='MESH'];ok('names without copies',not [m.name for m in bpy.data.meshes if re.search(r'\.\d{3}$',m.name) and 'Course sign' not in m.name],[m.name for m in bpy.data.meshes if re.search(r'\.\d{3}$',m.name) and 'Course sign' not in m.name][:5])
# ---- The railing on the aqueduct stands in the invisible walls of data/map_guards.csv, and nowhere else
import csv,railing
rows=[r for r in csv.DictReader(open(os.path.join(RACE,'../../data/map_guards.csv'),encoding='utf8')) if r['Name'].startswith('DownTheDrain_Aqueduct')]
if rows:
 p=np.array([v.co for q in bpy.data.objects if q.type=='MESH' and q.data.name.startswith('Aqueduct • railing') for v in q.data.vertices]);out=np.full(len(p),9.);ends=[]
 for r in rows:
  a,b=(np.array([float(r[k]) for k in ks]) for ks in (('X','Y'),('ToX','ToY')));d=b-a;l=np.hypot(*d);d/=l;t=(p[:,:2]-a)@d;n=(p[:,:2]-a)@np.array([d[1],-d[0]]);out=np.minimum(out,np.maximum.reduce([-n,n-float(r['Depth']),-t,t-l]));ends+=[a,b]
 far=max(min(float(np.hypot(*(np.array(k)-e))) for e in ends) for L in railing.LINES.values() for k in L);ok('the railing stands in the invisible walls',len(rows)==4 and out.max()<.03 and far<.1,f'{len(rows)} walls, at most {max(0,out.max()):.2f} m outside')
else:print('--    no invisible walls on the aqueduct in data/map_guards.csv, so the railing was not compared')
# ---- Nothing new in the way: from the road's surface up to 6 m, inside the kerbs
S=np.arange(-40,R.L+40,.5);S=S[[not any(j[0]<k<j[0]+j[4] for j in R.jumps) for k in S]];x,y,_=R.line(S);from scipy.spatial import cKDTree
lanes=[(cKDTree(np.c_[x,y]),R.racing(S)+0*S,S,None)]
for i in (0,1):l=np.arange(0,R.cutlen(i),.5);c=R.short(i,l,0*l);lanes.append((cKDTree(np.c_[c[0],c[1]]),R.shortcut_width(i,l)+0*l,l,i))
free=re.compile('Flood|Packed|Kick|Runout|Pool|Line|boardwalk|curtain|Aqueduct|Floating roof|Headlands|Hinterland|planks|Containers|Ship • deck|Whirlpool|DROP|cargo span')
for q in coll('02').all_objects[:]+coll('04').all_objects[:]+coll('06').all_objects[:]+coll('07').all_objects[:]+coll('08').all_objects[:]+coll('09').all_objects[:]:
 if q.type!='MESH' or free.search(q.data.name):continue
 p=np.empty(len(q.data.vertices)*3,'f');q.data.vertices.foreach_get('co',p);p=p.reshape(-1,3)@np.array(q.matrix_world)[:3,:3].T+np.array(q.matrix_world)[:3,3];hit=0;deep=0.;where=[]
 for t,w,s,i in lanes:
  d,j=t.query(p[:,:2],distance_upper_bound=16);k=np.isfinite(d)
  if not k.any():continue
  j=j[k];h=p[k,2]-(R.surface(s[j],0*s[j]) if i is None else R.short(i,s[j],0*s[j])[2]);m=(d[k]<w[j]-(.7 if q.data.name[:4]=='Reed' or q.data.name=='Floating finish' else .05))&(h>.12)&(h<5.6);hit+=int(m.sum());deep=max(deep,float((w[j]-d[k])[m].max()) if m.any() else 0);where+=list(s[j][m][:1])
 if hit:ok('free road: '+q.name,False,f'{hit} points, up to {deep:.2f} m in, near {where[:3]}')
t=sum(sum(len(f.vertices)-2 for f in q.data.polygons) for q in D);print('objects',len(D),'meshes',len({q.data.name for q in D}),'triangles',t);print('ALL GOOD' if not bad else f'{bad} THINGS TO FIX');sys.exit(bad>0)
