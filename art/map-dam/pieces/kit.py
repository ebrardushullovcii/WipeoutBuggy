"""Shared tools for the dam's pieces: chunky painted shapes, letters as real geometry, lighter versions, saving and measuring.

Builds on Redwater's brush.py. A piece's build.py draws the same model four times, and `level()` says how fine: 0 is the map version, 3 the one for far away.
Paint goes into the points, in the color layer `Dye`, like everywhere on this map. Materials have the names and numbers of map-dam.blend."""
import bpy,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path.insert(0,os.path.join(HERE,'../../map-redwater/look'))
from brush import *
from brush import Batch as Brush
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
CONCRETE,STEEL,ORANGE,CREAM,TEAL,YELLOW,RUST,WOOD,ALGAE='a3b4bb','31566b','ff7a2f','fff1d8','2f8f8a','ffc93a','a8552f','c99f6d','4f9a6a'
NIGHT='1c2f3c';WHITE='ffffff';MUSSEL=('2b3f63','3a5688','22304d','c9d2dc')
LEVEL=[0]
def level():return LEVEL[0]
def seg(n,least=4):return max(least,int(round(n*(1.,.72,.46,.3)[level()])))
def light(c,t=.25):return mix(c,WHITE,t)
def dark(c,t=.3):return mix(c,NIGHT,t)

# ---- Noise for worn paint
_n=np.random.default_rng(5).uniform(0,1,(32,32,32))
def noise3(p,f=1.):
 q=[c*f for c in p];i=[floor(c) for c in q];t=[(c-k)*(c-k)*(3-2*(c-k)) for c,k in zip(q,i)];r=0.
 for a in (0,1):
  for b in (0,1):
   for c in (0,1):r+=_n[(i[0]+a)%32,(i[1]+b)%32,(i[2]+c)%32]*(t[0] if a else 1-t[0])*(t[1] if b else 1-t[1])*(t[2] if c else 1-t[2])
 return float(r)
step=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(b-a),0),1))
def worn(col,rust=.0,f=1.3,spread=.12):
 """Paint that has seen weather: lighter and darker patches, and rust if asked for."""
 def c(p):
  k=1+spread*(noise3(p,f)*2-1);r=step(.72,.9,noise3((p[0]+9,p[1],p[2]*.6),f*1.7))*rust;return np.clip(mix(rgb(col)*k,RUST,r),0,1)
 return c
def drowned(col,line,strong=.55,ring=True):
 """The same paint after years under water: algae below the line, a pale ring at the line, clean above it."""
 inner=col if callable(col) else worn(col)
 def c(p):
  z=p[2];q=rgb(inner(p));wob=line+.12*(noise3(p,1.1)-.5)
  if z<wob:a=strong*(.35+.9*step(.35,.75,noise3(p,1.6)))*(.75+.25*step(line-2,line,z));q=mix(q,mix(ALGAE,'2c6a55',noise3(p,.7)),min(a,.86))
  if ring:q=mix(q,'e9efe2',.72*exp(-((z-wob)/.16)**2))
  return np.clip(q,0,1)
 return c

class Batch(Brush):
 """Rounds get fewer sides in the lighter versions by themselves. Paint that is a function always gets the finished place of a point."""
 def add(s,pts,faces,col,smooth=False,M=None,jit=.03,middle=None):
  if M is not None:pts=[M@V(p) for p in pts];middle=M@V(middle) if middle is not None else None
  Brush.add(s,pts,faces,col,smooth,None,jit,middle)
 def lathe(s,prof,n,col,M=None,smooth=True,cap=(True,True),turn=0.,squash=1.):Brush.lathe(s,prof,seg(n),col,M,smooth,cap,turn,squash)
 def tube(s,path,r,n,col,M=None,smooth=True,cap=True):Brush.tube(s,path,r,seg(n,3),col,M,smooth,cap)
 def box(s,p,d,col,M=None,ch=.05,edge=1.16):
  """Chamfered box, plain in the lightest versions."""
  if level()<2:
   if not callable(col):return Brush.box(s,p,d,col,M,ch,edge)
   k=len(s.c);Brush.box(s,p,d,CREAM,M,ch,1.);s.c[k:]=[[np.clip(rgb(col(s.v[q])),0,1) for q in f] for f in s.f[k:]];return
  a,b,c=(q/2 for q in d);P=[(p[0]+i*a,p[1]+j*b,p[2]+k*c) for i in (-1,1) for j in (-1,1) for k in (-1,1)];s.add(P,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]],col,False,M,.02,p)
 def egg(s,c,r,n,m,col,M=None,jit=0.):
  """Ball or egg. c: middle, r: three radii."""
  n,m=seg(n),seg(m,3);P=[(c[0]+r[0]*sin(pi*j/m)*cos(tau*i/n),c[1]+r[1]*sin(pi*j/m)*sin(tau*i/n),c[2]+r[2]*cos(pi*j/m)) for j in range(1,m) for i in range(n)]+[(c[0],c[1],c[2]+r[2]),(c[0],c[1],c[2]-r[2])];t=len(P)-2
  F=[[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n] for j in range(m-2) for i in range(n)]+[[t,i,(i+1)%n] for i in range(n)]+[[t+1,(m-2)*n+(i+1)%n,(m-2)*n+i] for i in range(n)];s.add(P,F,col,True,M,jit,c)
 def torus(s,R,r,n,m,col,M=None):
  """Swim ring around Z. col: one colour, a list of colours one after the other around the ring, or a function of the point."""
  n,m=seg(n,8),seg(m,4)
  if isinstance(col,list):n=max(len(col),n//len(col)*len(col))
  P=[((R+r*cos(tau*j/m))*cos(tau*i/n),(R+r*cos(tau*j/m))*sin(tau*i/n),r*sin(tau*j/m)) for i in range(n) for j in range(m)]
  s.add(P,[[i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m] for i in range(n) for j in range(m)],[col[i*len(col)//n] for i in range(n) for j in range(m)] if isinstance(col,list) else col,True,M,0)
 def sheet(s,put,us,vs,col,smooth=False,jit=0.):
  """A grid of faces on any surface: put(u, v) gives the point. Its paint runs smoothly from point to point."""
  n=len(us);s.add([put(u,v) for v in vs for u in us],[[j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i] for j in range(len(vs)-1) for i in range(n-1)],col,smooth,None,jit)
 def slab(s,shape,z0,z1,col,M=None,edge=None,bevel=0.):
  """A flat shape with a thickness. shape: outline, counterclockwise, seen from +Z."""
  E=[V(p).to_2d() for p in shape];n=len(E);_,_,T,*_=delaunay_2d_cdt(E,[],[list(range(n))],1,1e-6);T=[list(f) if (E[f[1]]-E[f[0]]).cross(E[f[2]]-E[f[0]])>0 else list(f)[::-1] for f in T]
  s.add([(p.x,p.y,z1) for p in E],T,col,False,M,.01);s.add([(p.x,p.y,z0) for p in E],[f[::-1] for f in T],col,False,M,.01)
  s.add([(p.x,p.y,z) for z in (z0,z1) for p in E],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],edge if edge is not None else dark(col,.2),False,M,.01)

# ---- Letters in the game's own font. Only their shapes end up in the file
_font=[]
def font():
 if not _font:_font.append(bpy.data.fonts.load(os.path.join(HERE,'../../screens/fonts/BowlbyOne-Regular.ttf')))
 return _font[0]
def flat(M):return lambda u,v,d:M@V((u,v,d))
def face(o,right,up):
 """A flat place to write on: middle, direction of the text, direction of up. It looks along right x up."""
 r,u=V(right).normalized(),V(up).normalized();return Matrix.Translation(o)@Matrix((r,u,r.cross(u))).transposed().to_4x4()
def simple(P,tol):
 """Fewer points on a closed outline. Sharp corners stay."""
 def cut(Q):
  if len(Q)<3:return Q[:1]
  a,b=Q[0],Q[-1];d=b-a;L=d.length;far=[abs(d.x*(q.y-a.y)-d.y*(q.x-a.x))/L if L>1e-9 else (q-a).length for q in Q[1:-1]];i=max(range(len(far)),key=far.__getitem__);return cut(Q[:i+2])+cut(Q[i+1:]) if far[i]>tol else Q[:1]
 n=len(P);turn=lambda i:(P[i]-P[i-1]).angle(P[(i+1)%n]-P[i],0.);K=[i for i in range(n) if turn(i)>.6]
 if len(K)<2:K=[0,max(range(n),key=lambda i:(P[i]-P[0]).length)]
 return [q for a,b in zip(K,K[1:]+[K[0]+n]) for q in cut([P[i%n] for i in range(a,b+1)])]
def outlines(text):
 cu=bpy.data.curves.new('t','FONT');cu.body=text;cu.font=font();cu.size=1;cu.space_character=1.04;cu.space_line=.95;cu.align_x='CENTER'
 o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();out=[]
 for q in o.to_curve(bpy.context.evaluated_depsgraph_get()).splines:
  B=q.bezier_points;Q=[]
  for i,e in enumerate(B):
   f=B[(i+1)%len(B)]
   for t in (0,.25,.5,.75):
    r=e.co*(1-t)**3+e.handle_right*3*t*(1-t)**2+f.handle_left*3*t*t*(1-t)+f.co*t**3
    if not Q or (r-Q[-1]).length>.012 and (r-Q[0]).length>.012:Q.append(r)
  if max((r-Q[0]).length for r in Q)>.03:out.append(Q)                   # the font has a few crumbs
 o.to_curve_clear();bpy.data.objects.remove(o);bpy.data.curves.remove(cu);return out
def words(b,put,text,width,height,col,u=0.,v=0.,d=.05,sides=False,tol=.018,edge=None,fit=True,stretch=False):
 """Text fitted into width x height around (u, v), lying d above the surface. put(u, v, d) gives the point. sides: letters as thick as d. stretch: fill all of it."""
 L=outlines(text);A=[p for Q in L for p in Q];lo=[min(p[i] for p in A) for i in (0,1)];hi=[max(p[i] for p in A) for i in (0,1)];k=min(width/(hi[0]-lo[0]),height/(hi[1]-lo[1]));ky=height/(hi[1]-lo[1]) if stretch else k;k=width/(hi[0]-lo[0]) if stretch else k
 L=[simple(Q,tol*(1,2.2,4.,7.)[level()]) for Q in L];L=[Q for Q in L if len(Q)>2];at_=lambda p,z:put(u+(p.x-(lo[0]+hi[0])/2)*k,v+(p.y-(lo[1]+hi[1])/2)*ky,z);E=[];rings=[]
 for Q in L:rings.append(list(range(len(E),len(E)+len(Q))));E+=[q.to_2d() for q in Q]
 E,_,T,*_=delaunay_2d_cdt(E,[],rings,1,1e-6);inside=lambda x,y:sum((Q[j].y>y)!=(Q[j-1].y>y) and x<(Q[j-1].x-Q[j].x)*(y-Q[j].y)/(Q[j-1].y-Q[j].y)+Q[j].x for Q in L for j in range(len(Q)))%2
 F=[list(f) if (E[f[1]]-E[f[0]]).cross(E[f[2]]-E[f[0]])>0 else list(f)[::-1] for f in T if inside(*(sum((E[q] for q in f),V((0,0)))/3))];b.add([at_(p,d) for p in E],F,col,False,None,0)
 if sides and level()<2:
  for Q in L:
   n=len(Q);S=[]
   for j in range(n):
    a,c=Q[j],Q[(j+1)%n];m=(a+c)/2;e=(c-a).normalized()*1e-4;S.append([j,(j+1)%n,n+(j+1)%n,n+j][::1 if inside(m.x-e.y,m.y+e.x) else -1])
   b.add([at_(p,z) for z in (-.02,d) for p in Q],S,edge if edge is not None else dark(col,.35) if not callable(col) else NIGHT,False,None,0)
 return k*(hi[0]-lo[0]),k*(hi[1]-lo[1])

# ---- Things that live where the lake was
def mussels(b,M,n=6,r=.12,seed=0):
 """A cluster of mussels on a surface. M: middle, looking along +Z."""
 q=Random(seed)
 if level()>1:return
 for i in range(n if level()==0 else n//2):
  a,d=q.uniform(0,tau),r*1.5*sqrt(q.random())*sqrt(n/6);k=r*q.uniform(.7,1.2);T=M@at(d*cos(a),d*sin(a))@rot('Z',q.uniform(0,360))@rot('Y',q.uniform(-13,13));c=MUSSEL[q.choice((0,0,1,1,2,3))]
  P=[(-k,0,0),(-.3*k,.42*k,0),(.5*k,.46*k,0),(k,0,0),(.5*k,-.46*k,0),(-.3*k,-.42*k,0),(-.35*k,0,.36*k),(.45*k,0,.44*k)]
  b.add(P,[[0,6,1],[1,6,7,2],[2,7,3],[3,7,4],[4,7,6,5],[5,6,0]],[c,light(c,.18),c,c,light(c,.05),c],False,T,.05,(0,0,-k))
def starfish(b,M,r=.2,col='ff8a5c'):
 if level()>1:return
 P=[(0,0,.32*r)]+[((r if i%2==0 else .42*r)*cos(tau*i/10),(r if i%2==0 else .42*r)*sin(tau*i/10),0.02*r if i%2==0 else .05*r) for i in range(10)];b.add(P,[[0,1+i,1+(i+1)%10] for i in range(10)],[col,light(col,.2)]*5,False,M,0,(0,0,-r))
def weed(b,p,out,n=3,l=.7,seed=0):
 """Strands of dried weed that hang down from p. out: the direction away from the wall."""
 q=Random(seed);o=V(out).normalized();s=o.cross(Z).normalized()
 if level()>1:return
 for i in range(n):
  w=.05*q.uniform(.7,1.3);L=l*q.uniform(.6,1.2);x=(i-(n-1)/2)*.1;c=mix('6f8f2f',ALGAE,q.random());R=[V(p)+s*(x+.05*sin(3*t+i))+o*(.02+.014*i+.05*sin(pi*t))-Z*(L*t) for t in (0,.35,.7,1)]
  W=[w,w*1.2,w*.9,w*.15];A=[r-s*k for r,k in zip(R,W)];B=[r+s*k for r,k in zip(R,W)];F=[[k,k+1,5+k,4+k] for k in range(3)]
  mid=sum(R,V())/4-o
  b.add(A+B,F,c,False,None,.04,mid);mid=sum(R,V())/4+o;b.add([r-o*.012 for r in A+B],F,dark(c,.25),False,None,.04,mid)
def bolt(b,M,r=.05,col=STEEL):
 if level()==0:b.lathe([(r,0),(r,r*.7),(r*.6,r)],6,col,M,False,(False,True))

# ---- Saving
KINDS=dict(concrete=('Concrete • wet',.35,.62,0,.03),enamel=('Dam enamel',.8,.36,0,.014),rusty=('Rusty steel',1.3,.58,0,.03),timber=('Soaked timber',1.4,.55,0,.03),lamp=('Signal lamp',0,.3,3.),leaves=('Autumn leaves',0,.6,.10));_mats={}
def material(k):
 if k not in _mats:_mats[k]=painted(*KINDS[k])
 return _mats[k]
def mesh(name,parts):
 """parts: {material: Batch}. Every point has one paint, so points on a hard colour edge are doubled. Shading stays smooth across them."""
 parts={k:b for k,b in parts.items() if b.f};vs=[];cs=[];fs=[];nors=[];slot=[];sm=[];key={}
 for m,b in enumerate(parts.values()):
  N=[V() for _ in b.v];faceN=[]
  for f,s in zip(b.f,b.sm):
   P=[b.v[i] for i in f];n=V()
   for i in range(1,len(P)-1):n+=(P[i]-P[0]).cross(P[i+1]-P[0])
   faceN.append(n.normalized())
   if s:
    for i in f:N[i]+=n
  for j,(f,c) in enumerate(zip(b.f,b.c)):
   g=[]
   for i,q in zip(f,c):
    k=(m,i,tuple(int(round(x*255)) for x in np.clip(q,0,1)))
    if k not in key:key[k]=len(vs);vs.append(tuple(b.v[i]));cs.append(k[2])
    g.append(key[k])
   fs.append(g);slot.append(m);sm.append(b.sm[j]);nors+=[tuple(N[i].normalized() if b.sm[j] else faceN[j]) for i in f]
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs)
 for k in parts:me.materials.append(material(k))
 me.polygons.foreach_set('material_index',slot);me.polygons.foreach_set('use_smooth',[True]*len(fs));a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT');C=np.ones((len(vs),4),'f');C[:,:3]=(np.array(cs)/255.)**2.2;a.data.foreach_set('color',C.ravel());me.color_attributes.active_color=a;me.color_attributes.render_color_index=0
 me.update();me.normals_split_custom_set(nors);me.update();return me
def tris(me):return sum(len(p.vertices)-2 for p in me.polygons)
def put_in(name,me,solid):
 o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o['solid']=int(solid);return o
def fresh():
 bpy.ops.wm.read_factory_settings(use_empty=True);_mats.clear();_font.clear();bpy.context.scene.unit_settings.system='METRIC'
def write(path):
 for f in list(bpy.data.fonts):bpy.data.fonts.remove(f)
 _font.clear();bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=path,compress=True)
def deliver(folder,file,models,solids):
 """models: {name: function that returns {material: Batch}}, solids: {name: Batch}. Writes file.blend for the map and file-lods.blend with the lighter versions."""
 fresh();count={}
 for n,f in models.items():LEVEL[0]=0;o=put_in(n,mesh(n,f()),0);count[n]=[tris(o.data)]
 for n,b in solids.items():o=put_in(n,mesh(n,{'concrete':b}),1);o.hide_render=True;o.display_type='WIRE';count[n]=[tris(o.data)]
 write(os.path.join(folder,file+'.blend'));fresh()
 for n,f in models.items():
  for l in (1,2,3):LEVEL[0]=l;q='%s_LOD%d'%(n,l);o=put_in(q,mesh(q,f()),0);count[n].append(tris(o.data))
 LEVEL[0]=0;write(os.path.join(folder,file+'-lods.blend'));print('TRIANGLES',count);return count

# ---- Boards, for everything built from wood
def boards(b,M,w,h,n,col,upright=True,d=.03,gap=.02,edge=.02,base=None):
 """A wall or floor of boards in the plane of M, from its middle: w wide, h high, n boards. col: colours one after the other, or a function of the number."""
 n=max(2,int(round(n*(1.,.7,.45,.2)[level()])));W=(w if upright else h)/n
 if base is not None:b.add([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[[0,1,2,3]],base,False,M,0)
 for i in range(n):
  o=-(w if upright else h)/2+W*(i+.5);a,c=(W/2-gap/2,h/2) if upright else (w/2,W/2-gap/2);x,y=(o,0) if upright else (0,o);k=col(i) if callable(col) else col[i%len(col)]
  if level()>1:b.add([(x-a,y-c,d),(x+a,y-c,d),(x+a,y+c,d),(x-a,y+c,d)],[[0,1,2,3]],k,False,M,.04);continue
  P=[(x+i_*a,y+j*c,0.) for i_,j in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(x+i_*(a-edge),y+j*(c-edge),d) for i_,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
  b.add(P,[[4,5,6,7]]+[[q,(q+1)%4,4+(q+1)%4,4+q] for q in range(4)],[k]+[mix(rgb(k),NIGHT,.18)]*4 if not callable(k) else k,False,M,.05)
def panel(b,M,w,h,d,face_col,rim_col,rim=.08):
 """A sign: a board with a raised rim, seen from the front and the sides. M is the middle of its back."""
 O=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)];I=[(x*(1-2*rim/w),y*(1-2*rim/h)) for x,y in O];P=[(*p,0) for p in O]+[(*p,d) for p in O]+[(*p,d) for p in I]+[(*p,d-.02) for p in I]
 b.add(P,[[r*4+i,r*4+(i+1)%4,r*4+4+(i+1)%4,r*4+4+i] for r in range(3) for i in range(4)],rim_col,False,M,.02);b.add([(*p,d-.02) for p in I],[[0,1,2,3]],face_col,False,M,0);return M@at(0,0,d-.02)
