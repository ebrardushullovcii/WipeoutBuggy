"""What the four canyon pieces share: Redwater's painting tools, the race's route, faces for pipes, and saving."""
import bpy,os,sys,importlib.util
HERE=os.path.dirname(os.path.abspath(__file__));PIECES=os.path.dirname(HERE);RACE=os.path.normpath(os.path.join(PIECES,'..','..'));ART=os.path.dirname(RACE)
sys.path[:0]=[HERE,os.path.join(ART,'map-redwater','look'),os.path.join(RACE,'source')]
_s=importlib.util.spec_from_file_location('water_mine',os.path.join(ART,'map-redwater','pieces','water-mine','build.py'));mine=importlib.util.module_from_spec(_s);sys.modules['water_mine']=mine;_s.loader.exec_module(mine)
from brush import *
from mine_names import *
import route as R
import numpy as np
CORAL,CORAL2='e0553c','ee7a52';PIPE_A,PIPE_B='1b8d97','23a0a6';INSIDE='1c2b38';CREAM='ffe9cc'
KINDS=['enamel','brass','cedar','stone','drop']
def materials():
 """The same five materials as Redwater's finished map. An import that knows them by name can reuse its own."""
 paint=painted('Redwater enamel',.98,.42,0,.014);brass=painted('Redwater brass',.7,.27,0,.01);brass.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.35
 return [paint,brass,painted('Redwater cedar',1.5,.66,0,.024),painted('Redwater stone',.43,.82,0,.05),painted('Redwater drop',0,.06,.45)]
class Part:
 """One mesh out of up to five batches, one for each material. T is put in front of every point when it is saved."""
 def __init__(s,seed=1):
  for i,k in enumerate(KINDS):setattr(s,k,Batch(seed*10+i))
  s.uv=None
 def save(s,name,mats,solid,T=Matrix(),at_=Matrix(),**more):
  me=bpy.data.meshes.new(name);v=[];f=[];k=[];sm=[];c=[];i=0
  for key,m in zip(KINDS,mats):
   b=getattr(s,key)
   if not b.f:continue
   n=len(v);v+=[tuple(T@p) for p in b.v];f+=[tuple(n+q for q in p) for p in b.f];k+=[i]*len(b.f);sm+=b.sm;c+=[np.array(q) for q in b.c];me.materials.append(m);i+=1
  me.from_pydata(v,[],f);me.polygons.foreach_set('use_smooth',sm);me.polygons.foreach_set('material_index',k)
  a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='CORNER');q=np.ones((len(me.loops),4),'f');q[:,:3]=np.clip(np.concatenate(c),0,1)**2.2
  a.data.foreach_set('color',q.ravel());me.color_attributes.active_color=a;me.color_attributes.render_color_index=0;me.update()
  o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.matrix_world=at_;o['solid']=int(solid)
  for key,val in more.items():o[key]=val
  print('%-30s %6d triangles, %s'%(name,sum(len(p.vertices)-2 for p in me.polygons),'solid' if solid else 'only to look at'));return o
def lighter(o,share):
 """A second mesh with fewer triangles for far away."""
 n=o.name+' • far';m=o.modifiers.new('d','DECIMATE');m.ratio=share;me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));o.modifiers.remove(m);me.validate();me.name=n
 q=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(q);q.matrix_world=o.matrix_world;q['solid']=0;q.hide_render=True;q.hide_set(True);print('%-30s %6d triangles'%(n,sum(len(p.vertices)-2 for p in me.polygons)));return q
def fresh(name):bpy.ops.wm.read_factory_settings(use_empty=True);bpy.context.scene.name=name;return materials()
def store(file):
 for f in list(bpy.data.fonts):bpy.data.fonts.remove(f)
 bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.environ.get('SAVE_IN',PIECES),file),compress=True)
def along(p,q):
 """A matrix at p whose Z looks at q."""
 p,q=V(p),V(q);t=(q-p).normalized();x=(Z.cross(t) if abs(t.z)<.98 else X).normalized();y=t.cross(x);M=Matrix((x,y,t)).transposed().to_4x4();M.translation=p;return M
def hollow(part,M,h0,h1,r,cols,n=18,ring=2.05,wall=.22,ends=(1,1),step=3.,rings=()):
 """A length of pipe along the Z of M: panels, brass flanges with bolts, dark open ends. ends: which ends get a flange."""
 b=part.enamel;g=part.brass;k=max(1,round((h1-h0)/step));hs=[h0+(h1-h0)*i/k for i in range(k+1)]
 prof=[];col=[]
 for i,(a,c) in enumerate(zip(hs,hs[1:])):
  tone=cols[i%len(cols)];prof+=[(r,a+.0),(r,a+.1),(r,c-.1)];col+=[mix(tone,NIGHT,.42),mix(tone,'ffffff',.04),tone]
 prof.append((r,h1));b.lathe(prof,n,col[:len(prof)-1],M,True,(False,False))
 for e,h,s in ((ends[0],h0,1),(ends[1],h1,-1)):
  if not e:continue
  f=.42;lo,hi=(h,h+f) if s>0 else (h-f,h);g.lathe([(r-.02,lo),(ring-.07,lo),(ring,lo+.07),(ring,hi-.07),(ring-.07,hi),(r-.02,hi)],n,[BRASS[0],BRASS[1],BRASS[1],BRASS[1],BRASS[0]],M,False,(False,False))
  # the open end: thickness of the wall, then dark inside
  A=M if s>0 else M@at(0,0,h)@rot('X',180)@at(0,0,0);z0=h if s>0 else 0
  P=[(r+.01,z0),(r-wall,z0),(r-wall,z0+1.4),(.01,z0+1.45)];b.lathe(P,n,[mix(cols[0],'ffffff',.25),mix(INSIDE,cols[0],.35),INSIDE],A,False,(False,False))
  for i in range(10):
   a=tau*(i+.5)/10;h2=hi+.0 if s>0 else lo;g.lathe([(.13,-.02),(.13,.1),(.07,.15)],6,BRASS[2],M@at((ring+r)/2*cos(a),(ring+r)/2*sin(a),h2)@(Matrix() if s>0 else rot('X',180)),False,(False,True))
 for h in rings:g.lathe([(r,h-.2),(r+.13,h-.15),(r+.13,h+.15),(r,h+.2)],n,[BRASS[2],BRASS[1],BRASS[2]],M,False,(False,False))
def ball(b,M,r,bands,n=16,m=7,a1=180.):
 """A ball seen from +Z of M. bands: (angle up to, colour) from the pole on."""
 edges=[0.];cols=[]
 for a,c in bands:
  k=max(1,round((a-edges[-1])/(180/m/1.6)));s0=edges[-1]
  for i in range(k):edges.append(s0+(a-s0)*(i+1)/k);cols.append(c)
 b.lathe([(r*sin(radians(a)),r*cos(radians(a))) for a in edges][::-1],n,cols[::-1],M,True,(False,False))
def eye(part,M,r,look=(0,0),lid=30.,skin=CORAL,iris='2aa6a8',back=95.,low=None,tip=0.,closed=False):
 """A big round eye looking along the Z of M, with Y up. look: degrees right and up. lid: how high above the middle the upper lid ends, in degrees."""
 b=part.enamel;E_=M@rot('Y',look[0])@rot('X',-look[1])
 ball(b,E_,r,[(17,'1a1520'),(33,iris),(36,mix(iris,NIGHT,.55)),(back,'fffaf0')],18,9)
 g=E_@rot('X',-19)@rot('Y',15);ball(b,g,r*1.012,[(7,'ffffff')],8,9)
 part.brass.lathe([(r*.98,-r*.2),(r*1.16,-r*.2),(r*1.16,r*.02),(r*.99,r*.06)],20,[BRASS[2],BRASS[1],BRASS[1]],M,True,(False,False))
 if closed:ball(b,M@rot('X',180),r*1.02,[(60,mix(skin,NIGHT,.12)),(93,skin)],18,8)
 for up,h in ((1,lid),(-1,low)):
  if h is None:continue
  L=M@rot('Z',tip)@rot('X',-90 if up>0 else 90)@rot('X',(-h if up>0 else h));ball(b,L,r*1.07,[(84,skin),(90,mix(skin,NIGHT,.35))],18,8)
def wheel(part,M,r,t=.13,col=CORAL,spokes=5):
 """A valve wheel in the XY plane of M."""
 mine.hoop(part.enamel,r,t,M,[col],18,6)
 for i in range(spokes):block(part.enamel,(r*.5,0,0),(r,t*1.2,t),mix(col,NIGHT,.18),M@rot('Z',360*i/spokes+18))
 part.brass.lathe([(r*.3,-t),(r*.3,t*1.1),(r*.16,t*1.7)],10,[BRASS[1],BRASS[0]],M,False)
def plaster(b,wrap,x,y,a,s=1.):
 """A sticking plaster on a round pipe: a soft strip that follows wrap(x,y,height)."""
 n=9;ca,sa=cos(radians(a)),sin(radians(a));P=[];F=[];C=[]
 for i in range(n+1):
  t=-1+2*i/n;w=.24*s*(1 if abs(t)<.8 else .82)
  for j in (-1,-.4,.4,1):u=t*.85*s;v=j*w;P.append(wrap(x+u*ca-v*sa,y+u*sa+v*ca,.035+.03*(abs(j)<.5)))
 for i in range(n):
  for j in range(3):F.append([i*4+j,i*4+4+j,i*4+5+j,i*4+1+j]);C.append('fff3dc' if 3<=i<=5 else 'f0b98a' if (i+j)%2 else 'eab080')
 b.add(P,F,C,False,None,.01)
def sheetof(b,f,us,vs,col,smooth_=False,M=None):
 """A patch f(u,v)->point over two lists. col(u,v)->colour of each square."""
 n=len(us);P=[f(u,v) for v in vs for u in us];F=[];C=[]
 for j in range(len(vs)-1):
  for i in range(n-1):F.append([j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i]);C.append(col((us[i]+us[i+1])/2,(vs[j]+vs[j+1])/2))
 b.add(P,F,C,smooth_,M,0)
_ground=None
def ground(x,y):
 """Height of the race's ground, read from race-canyon.blend (the grid of Headlands • ground)."""
 global _ground
 if _ground is None:
  with bpy.data.libraries.load(os.path.join(RACE,'race-canyon.blend')) as (a,b):b.meshes=['Headlands • ground']
  me=b.meshes[0];c=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',c);c=c.reshape(-1,3);gx,gy=np.unique(c[:,0].round(3)),np.unique(c[:,1].round(3));_ground=gx,gy,c[:,2].reshape(len(gy),len(gx));bpy.data.meshes.remove(me)
 gx,gy,H=_ground;i=min(max((x-gx[0])/(gx[1]-gx[0]),0),len(gx)-1.001);j=min(max((y-gy[0])/(gy[1]-gy[0]),0),len(gy)-1.001);a,b=int(i),int(j);u,v=i-a,j-b
 return float((H[b,a]*(1-u)+H[b,a+1]*u)*(1-v)+(H[b+1,a]*(1-u)+H[b+1,a+1]*u)*v)
def road(p,u=0.,h=0.):
 """A point on the race's road: station, metres to the right, metres up."""
 x,y,z=R.cross(float(p),float(u));return V((float(x),float(y),float(z)+h))
def heading(p):return float(R.line(float(p))[2])
