# Mesh, material, rig and export helpers, from last-weapons, with flowing water instead of bed sheets. Metres, Z up, -Y forward.
import bpy,bmesh,os,sys,random
from math import *
from mathutils import Vector as V,Matrix,Euler,geometry
SRC=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
ROOT=os.path.dirname(SRC);sys.path.insert(0,SRC);sys.dont_write_bytecode=True
import regions
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1));I4=Matrix.Identity(4)
def T(p=(0,0,0),r=(0,0,0),s=1):
 s=(s,)*3 if isinstance(s,(int,float)) else s
 return Matrix.Translation(V(p))@Euler([radians(a) for a in r]).to_matrix().to_4x4()@Matrix.Diagonal((*s,1))
def aim(p,d,up=Z,s=1):
 # local +Z along d
 d=V(d).normalized();u=V(up);u=(u-d*u.dot(d));u=u.normalized() if u.length>1e-4 else d.orthogonal().normalized()
 x=u.cross(d);return Matrix.Translation(V(p))@Matrix((x,u,d)).transposed().to_4x4()@Matrix.Diagonal((s,s,s,1))
def catmull(p,k=3,closed=False):
 dim=len(p[0]) if hasattr(p[0],'__len__') else 1;q=[V(a) if dim>1 else a for a in p];n=len(q);o=[]
 for i in range(n if closed else n-1):
  g=(lambda j:q[j%n]) if closed else (lambda j:q[max(0,min(n-1,j))])
  a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
  for j in range(k):
   t=j/k;o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
 return o if closed else o+[q[-1]]
MATS=['paint','glow','glass','hot','water','fire'];MAT={};SET='Steady'   # the two merges have maps of their own, SET='Merge'
def materials():
 def img(n,cs='sRGB'):
  i=bpy.data.images.load(SRC+'/maps/'+n+'.png',check_existing=True);i.colorspace_settings.name=cs;i.pack();return i
 P,O=img(SET+'_Paint'),img(SET+'_ORM','Non-Color')
 for k,name in zip(MATS,['M_%s_%s'%(SET,q) for q in('Paint','Glow','Glass','Hot','Water')+('Fire',)*(SET=='Merge')]):
  m=bpy.data.materials.new(name);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];MAT[k]=m
  a=t.nodes.new('ShaderNodeTexImage');a.image=img('Steady_Water') if k=='water' else img('Merge_Fire') if k=='fire' else P;a.location=(-700,300);t.links.new(a.outputs[0],b.inputs['Base Color'])
  if k not in('water','fire'):
   o=t.nodes.new('ShaderNodeTexImage');o.image=O;o.location=(-700,-50);s=t.nodes.new('ShaderNodeSeparateColor');s.location=(-380,-50);t.links.new(o.outputs[0],s.inputs[0]);t.links.new(s.outputs[1],b.inputs['Roughness']);t.links.new(s.outputs[2],b.inputs['Metallic'])
  else:b.inputs['Roughness'].default_value=.12
  if k in('glow','hot','water','fire'):t.links.new(a.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value={'glow':.60,'hot':1.7,'water':.35,'fire':1.1}[k]
  if k=='glass':b.inputs['Alpha'].default_value=.2;m.surface_render_method='BLENDED'
class B:
 def __init__(s):s.v=[];s.f=[];s.uv=[];s.mi=[];s.w=[];s.M=I4.copy();s.mat='paint';s.bone=None;s.stack=[]
 def at(s,p=(0,0,0),r=(0,0,0),k=1):return s.on(T(p,r,k))
 def on(s,M):s.stack.append(s.M.copy());s.M=s.M@M;return s
 def __enter__(s):return s
 def __exit__(s,*a):s.M=s.stack.pop()
 def vt(s,p,w=None):s.v.append(s.M@V(p));s.w.append(w or s.bone);return len(s.v)-1
 def fc(s,i,sw,uv=None):
  i=list(i);s.f.append(i);s.uv.append([sw,uv]);s.mi.append(MATS.index(s.mat))
 def close(s,v0,f0,out=None):
  # orient a finished primitive, then lay the paint gradient bottom to top
  fs=range(f0,len(s.f));c=sum((s.v[i] for i in range(v0,len(s.v))),V((0,0,0)))/max(1,len(s.v)-v0);vol=0
  for k in fs:
   q=[s.v[i] for i in s.f[k]]
   for a in range(1,len(q)-1):
    n=(q[a]-q[0]).cross(q[a+1]-q[0]);vol+=n.dot(out) if out else (q[0]-c).dot(n)
  if vol<0:
   for k in fs:
    s.f[k].reverse()
    if s.uv[k][1]:s.uv[k][1]=s.uv[k][1][::-1]
  P=s.v[v0:]
  if not P:return
  zs=[p.z for p in P];us=[p.x+.7*p.y for p in P];z0,z1,u0,u1=min(zs),max(zs),min(us),max(us)
  for k in fs:
   if s.uv[k][1] is None:s.uv[k][1]=[(.06+.88*(s.v[i].x+.7*s.v[i].y-u0)/max(1e-6,u1-u0),.04+.92*(s.v[i].z-z0)/max(1e-6,z1-z0)) for i in s.f[k]]
 def loft(s,rows,sw,n=12,cap=True,k=1,ws=None,uv=None,ring=None,closed=False,fix=True,phase=0):
  # rows: centre, half-axis U, half-axis V. sw: name, per-row list or f(i,j)
  v0,f0=len(s.v),len(s.f);G=[]
  for i,(c,u,w) in enumerate(rows):
   c,u,w=V(c),V(u),V(w);kk=k[i] if isinstance(k,(list,tuple)) else k;b=ws[i] if ws else None
   if u.length<1e-5 and w.length<1e-5:G.append([s.vt(c,b)]);continue
   g=[]
   for j in range(n):
    t=tau*(j+phase)/n;a,d=sin(t),-cos(t)
    if ring:a,d=ring(i,a,d)
    g.append(s.vt(c+u*copysign(abs(a)**kk,a)+w*copysign(abs(d)**kk,d),b))
   G.append(g)
  N=len(G)
  for i in range(N if closed else N-1):
   a,b=G[i],G[(i+1)%N]
   for j in range(n):
    q=[(a[j%len(a)],(j/n,i/(N-1 or 1))),(a[(j+1)%len(a)],((j+1)/n,i/(N-1 or 1))),(b[(j+1)%len(b)],((j+1)/n,(i+1)/(N-1 or 1))),(b[j%len(b)],(j/n,(i+1)/(N-1 or 1)))]
    seen=set();q=[z for z in q if not(z[0] in seen or seen.add(z[0]))]
    if len(q)<3:continue
    m=sw(i,j) if callable(sw) else sw[min(i,len(sw)-1)] if isinstance(sw,(list,tuple)) else sw
    s.fc([z[0] for z in q],m,[uv(*z[1]) for z in q] if uv else None)
  if cap and not closed:
   for e,i in((G[0],0),(G[-1],N-2)):
    if len(e)>2:
     m=sw(i,0) if callable(sw) else sw[min(i,len(sw)-1)] if isinstance(sw,(list,tuple)) else sw
     s.fc(e[::-1] if i==0 else e,m,None)
  if fix:s.close(v0,f0)
  return G
 def tube(s,path,r,sw,n=8,up=None,sm=0,cap=True,ws=None,closed=False,ends=False,uv=None,k=1):
  p=[V(a) for a in path];r=list(r) if isinstance(r,list) else [r]*len(p)
  if sm:
   r2=[(a if isinstance(a,(tuple,list)) else (a,a)) for a in r];p=catmull(p,sm,closed);r2=catmull([V((*a,0)) for a in r2],sm,closed);r=[(max(0,a.x),max(0,a.y)) for a in r2]
   if ws:ws=[w for w in ws[:-1] for _ in range(sm)]+[ws[-1]]
   if isinstance(sw,(list,tuple)):sw=[w for w in sw for _ in range(sm)]
  if ends:
   # soft hemispherical ends
   a=r[0] if not isinstance(r[0],tuple) else r[0][0];b=r[-1] if not isinstance(r[-1],tuple) else r[-1][0]
   d0=(p[0]-p[1]).normalized();d1=(p[-1]-p[-2]).normalized();g=lambda q,f:tuple(z*f for z in q) if isinstance(q,tuple) else q*f
   p=[p[0]+d0*a*.98,p[0]+d0*a*.7]+p+[p[-1]+d1*b*.7,p[-1]+d1*b*.98];r=[g(r[0],.0),g(r[0],.72)]+r+[g(r[-1],.72),g(r[-1],0)]
   if ws:ws=[ws[0]]*2+list(ws)+[ws[-1]]*2
   if isinstance(sw,(list,tuple)):sw=[sw[0]]*2+list(sw)+[sw[-1]]*3
  N=len(p);tn=[]
  for i in range(N):
   a=p[(i-1)%N] if closed or i else p[0];b=p[(i+1)%N] if closed or i<N-1 else p[-1];tn.append((b-a).normalized())
  u=V(up) if up is not None else (Z if abs(tn[0].z)<.8 else X);u=(u-tn[0]*u.dot(tn[0])).normalized();rows=[]
  for i in range(N):
   u=(u-tn[i]*u.dot(tn[i])).normalized();w=tn[i].cross(u);a=r[i] if isinstance(r[i],(tuple,list)) else (r[i],r[i]);rows.append((p[i],w*a[0],u*a[1]))
  return s.loft(rows,sw,n,cap,k,ws,uv,closed=closed)
 def ball(s,c,r,sw,n=12,l=7,rot=(0,0,0),k=1,uv=None,z0=0,z1=1,phase=0):
  r=(r,)*3 if isinstance(r,(int,float)) else r
  with s.at(c,rot):
   rows=[]
   for i in range(l+1):
    t=-pi/2+pi*(z0+(z1-z0)*i/l);h=sin(t);q=max(0,cos(t));q=0 if q<1e-4 else q**k;rows.append(((0,0,r[2]*copysign(abs(h)**k,h)),X*r[0]*q,Y*r[1]*q))
   return s.loft(rows,sw,n,True,k,uv=uv,phase=phase)
 def lathe(s,prof,sw,n=16,M=None,uv=None,cap=True,k=1,phase=0):
  with s.on(M or I4):return s.loft([((0,0,z),X*r,Y*r) for r,z in prof],sw,n,cap,k,uv=uv,phase=phase)
 def ring(s,c,rad,r,sw,n=24,m=6,M=None):
  with s.on(M or I4):
   c=V(c);R2=rad if isinstance(rad,tuple) else (rad,rad)
   return s.tube([c+V((R2[0]*cos(tau*i/n),R2[1]*sin(tau*i/n),0)) for i in range(n)],r,sw,m,up=Z,closed=True)
 def prism(s,pts,h,sw,side=None,bev=0,M=None,art=None,back=True,dome=0):
  # outline in XY, extruded along Z. art=(region,x0,y0,x1,y1) paints both faces
  with s.on(M or I4):
   v0,f0=len(s.v),len(s.f);p=[V((a[0],a[1])) for a in pts];n=len(p)
   if sum(p[i].x*p[(i+1)%n].y-p[(i+1)%n].x*p[i].y for i in range(n))<0:p.reverse()
   def ins(d):
    o=[]
    for i in range(n):
     a,b,c=p[i-1],p[i],p[(i+1)%n];e,f=(b-a).normalized(),(c-b).normalized();m=V((-e.y-f.y,e.x+f.x));L=m.length;m=m/L if L>1e-6 else V((-e.y,e.x));o.append(b+m*d/max(.35,m.dot(V((-e.y,e.x)))))
    return o
   lay=[(ins(bev),-h/2),(p,-h/2+bev),(p,h/2-bev),(ins(bev),h/2)] if bev else [(p,-h/2),(p,h/2)]
   G=[[s.vt((q.x,q.y,z)) for q in o] for o,z in lay]
   for i in range(len(G)-1):
    for j in range(n):s.fc([G[i][j],G[i][(j+1)%n],G[i+1][(j+1)%n],G[i+1][j]],side or sw)
   for o,g,rev in((lay[0][0],G[0],1),(lay[-1][0],G[-1],0)):
    if rev and not back:continue
    tri=geometry.tessellate_polygon([[V((q.x,q.y,0)) for q in o]])
    for t in tri:
     a,b,c=[o[i] for i in t];t=list(t) if ((b-a).x*(c-a).y-(b-a).y*(c-a).x)>0 else list(t)[::-1]
     if rev:t=t[::-1]
     uv=[((o[i].x-art[1])/(art[3]-art[1]),(o[i].y-art[2])/(art[4]-art[2])) for i in t] if art else None
     if rev and uv:uv=[(1-a,b) for a,b in uv]
     s.fc([g[i] for i in t],art[0] if art else sw,uv)
   s.close(v0,f0)
 def box(s,size,sw,bev=.03,M=None,seg=2,faces=None):
  bm=bmesh.new();bmesh.ops.create_cube(bm,size=1)
  for v in bm.verts:v.co=V((v.co.x*size[0],v.co.y*size[1],v.co.z*size[2]))
  if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=seg,profile=.5,affect='EDGES')
  with s.on(M or I4):
   v0,f0=len(s.v),len(s.f);bm.verts.index_update()
   for v in bm.verts:s.vt(v.co)
   for f in bm.faces:s.fc([v0+v.index for v in f.verts],sw)
   s.close(v0,f0)
  bm.free()
 def disc(s,c,d,r,art,n=20,up=Z,bulge=0,rot=0):
  r=r if isinstance(r,tuple) else (r,r);v0,f0=len(s.v),len(s.f)
  with s.on(aim(c,d,up)):
   m=s.vt((0,0,bulge));e=[s.vt((r[0]*cos(tau*i/n),r[1]*sin(tau*i/n),0)) for i in range(n)]
   U=lambda i:(.5+.485*cos(tau*i/n+rot),.5+.485*sin(tau*i/n+rot))
   for i in range(n):s.fc([m,e[i],e[(i+1)%n]],art,[(.5,.5),U(i),U(i+1)])
  s.close(v0,f0,(s.M.to_3x3()@V(d)))
 def eye(s,c,r,d,up=Z,look=(0,0),art='eye',n=14,flat=.55,rim='ink',z=1.0,span=.96):
  # domed eyeball with the painted iris, plus a dark liner behind it
  r=r if isinstance(r,tuple) else (r,r)
  with s.on(aim(c,d,up)):
   v0,f0=len(s.v),len(s.f);G=[[s.vt((0,0,r[0]*flat))]]
   for t in(.42,.78,1):G.append([s.vt((r[0]*t*cos(tau*i/n),r[1]*t*sin(tau*i/n),r[0]*flat*sqrt(max(0,1-t*t)))) for i in range(n)])
   def uv(t,i):
    q=lambda a:max(.03,min(.97,a));return (q(.5+.5*span*(t*cos(tau*i/n)-look[0])/z),q(.5+.5*span*(t*sin(tau*i/n)*r[1]/r[0]-look[1])/z))
   for i in range(n):
    s.fc([G[0][0],G[1][i],G[1][(i+1)%n]],art,[uv(0,0),uv(.42,i),uv(.42,i+1)])
    for a,b,t,w in((1,2,.42,.78),(2,3,.78,1)):s.fc([G[a][i],G[b][i],G[b][(i+1)%n],G[a][(i+1)%n]],art,[uv(t,i),uv(w,i),uv(w,i+1),uv(t,i+1)])
   s.close(v0,f0,(s.M.to_3x3()@Z))
   if rim:s.lathe([(1.0*r[0],-.35*r[0]),(1.13*r[0],-.1*r[0]),(1.12*r[0],.05*r[0]),(.97*r[0],.1*r[0])],rim,n,T(s=(1,r[1]/r[0],1)),cap=False)
 def lid(s,c,r,d,up,sw,open_=.35,roll=0,flat=.62,n=14):
  # half-dome eyelid; open_ 0 = half shut, 1 = tucked away
  r=r if isinstance(r,tuple) else (r,r)
  with s.on(aim(c,d,up)@T(r=(0,0,roll))@T(s=(1,r[1]/r[0],flat))@T(r=(-90*open_,0,0))):
   q=r[0]*1.1;rows=[]
   for i in range(5):t=pi/2*i/4;rows.append(((0,q*sin(t),0),X*q*cos(t)*(i<4),Z*q*cos(t)*(i<4)))
   s.loft(rows,sw,n,True)
 def make(s,name,par=None,loc=(0,0,0),rig=None,sharp=42,col=None,rot=None):
  me=bpy.data.meshes.new(name);L=V(loc);me.from_pydata([p-L for p in s.v],[],s.f);ob=bpy.data.objects.new(name,me);(col or COL).objects.link(ob);ob.parent=par;ob.location=L
  used=sorted(set(s.mi));[me.materials.append(MAT[MATS[i]]) for i in used];me.polygons.foreach_set('material_index',[used.index(i) for i in s.mi])
  A=[]
  for (reg,uv),mi in zip(s.uv,s.mi):
   for u,v in uv:
    if reg=='RAW':A+=[u,v]
    else:x,y,w,h=(regions.M if SET=='Merge' else regions.R)[reg];A+=[(x+4+u*(w-8))/2048,1-(y+h-4-v*(h-8))/2048]
  me.uv_layers.new(name='UVMap').data.foreach_set('uv',A);me.polygons.foreach_set('use_smooth',[True]*len(s.f));me.validate();me.set_sharp_from_angle(angle=radians(sharp))
  if rig:
   ob.parent=rig;gs={b.name:ob.vertex_groups.new(name=b.name) for b in rig.data.bones}
   for i,w in enumerate(s.w):
    for b,t in (w if isinstance(w,dict) else {w or 'root':1}).items():
     if t>.001:gs[b].add([i],t,'REPLACE')
   m=ob.modifiers.new('Rig','ARMATURE');m.object=rig
  if any(p.area<1e-9 for p in me.polygons):
   bm=bmesh.new();bm.from_mesh(me);bmesh.ops.dissolve_degenerate(bm,dist=2e-5,edges=bm.edges[:]);bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_area()<1e-9],context='FACES_ONLY');bm.to_mesh(me);bm.free()
  return ob
COL=None
def collection(n):
 global COL
 COL=bpy.data.collections.new(n);bpy.context.scene.collection.children.link(COL);return COL
def empty(n,par=None,p=(0,0,0),r=(0,0,0),size=.2,kind='PLAIN_AXES'):
 o=bpy.data.objects.new(n,None);COL.objects.link(o);o.parent=par;o.location=p;o.rotation_euler=[radians(a) for a in r];o.empty_display_size=size;o.empty_display_type=kind;return o
def armature(n,bones,par=None):
 # bones: name -> (head, tail, parent)
 d=bpy.data.armatures.new(n);o=bpy.data.objects.new(n,d);COL.objects.link(o);o.parent=par;bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT')
 for k,(h,t,p) in bones.items():
  b=d.edit_bones.new(k);b.head=h;b.tail=t
  if p:b.parent=d.edit_bones[p]
 bpy.ops.object.mode_set(mode='OBJECT');d.display_type='STICK'
 for p in o.pose.bones:p.rotation_mode='QUATERNION'
 return o
def turn(o,b,rx=0,ry=0,rz=0):
 # rotate a bone about the model's axes
 p=o.pose.bones[b];m=p.bone.matrix_local.to_3x3();p.rotation_quaternion=(m.transposed()@Euler([radians(a) for a in(rx,ry,rz)]).to_matrix()@m).to_quaternion()
def shift(o,b,v):p=o.pose.bones[b];p.location=p.bone.matrix_local.to_3x3().transposed()@V(v)
def smoothstep(a,b,x):t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)
def clip(obs,name,frames,pose,step=2):
 # pose(f) sets transforms; every listed object gets an NLA track of the same name
 obs=obs if isinstance(obs,(list,tuple)) else [obs];acts=[]
 for o in obs:
  a=bpy.data.actions.new(name if len(obs)==1 else name+' | '+o.name);o.animation_data_create();o.animation_data.action=a;acts.append(a)
 for f in sorted(set(list(range(1,frames+1,step))+[frames])):
  pose(f)
  for o in obs:
   if o.type=='ARMATURE':
    for p in o.pose.bones:
     for c in('location','rotation_quaternion','scale'):p.keyframe_insert(c,frame=f,group=p.name)
   else:
    for c in('location','rotation_euler','scale'):o.keyframe_insert(c,frame=f)
 for o,a in zip(obs,acts):
  o.animation_data.action=None;t=o.animation_data.nla_tracks.new();t.name=name;s=t.strips.new(name,1,a);t.mute=len(o.animation_data.nla_tracks)>1
def rest(o):
 for p in o.pose.bones:p.matrix_basis=I4.copy()
def tris(o):o.data.calc_loop_triangles();return len(o.data.loop_triangles)
def begin():
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.unit_settings.system='METRIC';s.render.fps=24;s.world=bpy.data.worlds.new('World');materials();return s

def frame(x,y,z,p=(0,0,0)):return Matrix.Translation(V(p))@Matrix((V(x),V(y),V(z))).transposed().to_4x4()
def SIDE(p=(0,0,0)):return frame(Y,Z,X,p)     # outline x -> +Y, y -> +Z
def FRONT(p=(0,0,0)):return frame(X,Z,-Y,p)   # faces the viewer in front
def BACK(p=(0,0,0)):return frame(-X,Z,Y,p)
def star(r,q=.45,n=5,rot=0):return [((r if i%2==0 else r*q)*sin(i*pi/n+rot),(r if i%2==0 else r*q)*cos(i*pi/n+rot)) for i in range(2*n)]

# ---- additions
WORK=ROOT+'/work';os.makedirs(WORK,exist_ok=True)
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
def interp(tab,x):
 for (a,p),(b,q) in zip(tab,tab[1:]):
  if x<=b:t=max(0,(x-a)/(b-a));return p+(q-p)*t
 return tab[-1][1]
def ease(K,f):
 # keys [(frame,value..)], smooth between them
 K=[(k[0],k[1:] if len(k)>2 else k[1]) for k in K]
 if f<=K[0][0]:return K[0][1]
 for (a,p),(b,q) in zip(K,K[1:]):
  if f<=b:
   t=smoothstep(a,b,f);return tuple(x+(y-x)*t for x,y in zip(p,q)) if isinstance(p,tuple) else p+(q-p)*t
 return K[-1][1]
def E3(rx=0,ry=0,rz=0):return Euler([radians(a) for a in(rx,ry,rz)]).to_matrix()
def about(p,R3=None,off=(0,0,0),k=1):
 # move from rest: turn and scale evenly around p, then shift
 p=V(p);return Matrix.Translation(p+V(off))@(R3.to_4x4() if R3 else I4)@Matrix.Scale(k,4)@Matrix.Translation(-p)
def absclip(rig,name,frames,fn,step=1):
 # fn(f) -> bone: movement from rest in model space. A bone left out follows its parent.
 B_=rig.data.bones;order=[];todo=[b for b in B_ if not b.parent]
 while todo:b=todo.pop(0);order.append(b);todo+=list(b.children)
 def pose(f):
  d=fn(f);D={}
  for b in order:
   P=D[b.parent.name] if b.parent else I4;D[b.name]=d.get(b.name,P);r=b.matrix_local;m=r.inverted()@P.inverted()@D[b.name]@r;p=rig.pose.bones[b.name];q=p.rotation_quaternion.copy();l,r2,s=m.decompose()
   if f>1 and q.dot(r2)<0:r2.negate()
   p.location=l;p.rotation_quaternion=r2;p.scale=s
 clip(rig,name,frames,pose,step)
 for a in bpy.data.actions:
  if a.name.startswith(name):
   for fc in curves(a):
    for k in fc.keyframe_points:k.interpolation='LINEAR'
 rest(rig)
def curves(a):
 for l in a.layers:
  for s in l.strips:
   for c in s.channelbags:yield from c.fcurves
def linear(name):
 for a in bpy.data.actions:
  if a.name.split(' | ')[0]==name:
   for fc in curves(a):
    for k in fc.keyframe_points:k.interpolation='LINEAR'
def patch(b,top,bot,fy,art,nu=14,nv=5,side='ink',depth=.12,bev=.0):
 # painted panel over a curved front. top(u),bot(u) in x,z; fy(x,z) front surface
 v0,f0=len(b.v),len(b.f);G=[]
 for j in range(nv+1):
  r=[]
  for i in range(nu+1):
   u=i/nu;a,c=V((*top(u),0)),V((*bot(u),0));p=c.lerp(a,j/nv);r.append(b.vt((p.x,fy(p.x,p.y),p.y)))
  G.append(r)
 for j in range(nv):
  for i in range(nu):b.fc([G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]],art,[(.02+.96*i/nu,.02+.96*j/nv),(.02+.96*(i+1)/nu,.02+.96*j/nv),(.02+.96*(i+1)/nu,.02+.96*(j+1)/nv),(.02+.96*i/nu,.02+.96*(j+1)/nv)])
 b.close(v0,f0,-Y)
 ed=[b.v[k].copy() for k in G[0]]+[b.v[G[j][-1]].copy() for j in range(1,nv+1)]+[b.v[k].copy() for k in G[-1][-2::-1]]+[b.v[G[j][0]].copy() for j in range(nv-1,0,-1)]
 M=b.M;b.M=I4;q=[]
 for p in ed:
  if not q or (p-q[-1]).length>.02:q.append(p)
 b.tube(q,depth,side,6,closed=True);b.M=M
def wrap(b,v0,Rr,z0=0,ang=0):
 # bend everything added since v0 around a vertical cylinder, so cloth follows the wind
 for i in range(v0,len(b.v)):
  p=b.v[i];a=p.x/Rr+radians(ang);r=Rr-p.y;b.v[i]=V((r*sin(a),-r*cos(a),p.z+z0))
def studio(dist=1):
 s=bpy.context.scene;s.render.engine='CYCLES';gpu();s.cycles.use_denoising=True;s.cycles.max_bounces=5;s.cycles.transparent_max_bounces=10;s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 collection('Studio (not exported)')
 def lite(n,r,e,c):l=bpy.data.lights.new(n,'SUN');l.energy=e;l.color=c;l.angle=.2;o=bpy.data.objects.new(n,l);COL.objects.link(o);o.rotation_euler=[radians(a) for a in r]
 lite('Key',(46,0,-34),3.6,(1,.94,.84));lite('Rim',(-60,0,20),2,(.8,.95,1));lite('Fill',(58,0,55),1,(.75,.88,1));s.world.use_nodes=True;w=s.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.6,.78,1,1);w.inputs[1].default_value=.6
def gpu():
 s=bpy.context.scene;[setattr(s.render,a,False) for a in dir(s.render) if a.startswith('use_stamp')];p=bpy.context.preferences.addons['cycles'].preferences;k='METAL' if sys.platform=='darwin' else 'OPTIX'
 try:
  p.compute_device_type=k;p.get_devices()
  for v in p.devices:v.use=v.type==k
  s.cycles.device='GPU' if any(v.use for v in p.devices if v.type==k) else 'CPU'
 except TypeError:s.cycles.device='CPU'
def show(obs):
 # render only these objects
 keep={o for r in obs for o in(r,*r.children_recursive)}
 for o in bpy.data.objects:
  if o.type in('MESH','CURVE'):o.hide_render=o not in keep
def snapshot(name,az,el,target,size,px=(600,700),spp=16,persp=True):
 s=bpy.context.scene;a,e=radians(az),radians(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));c=bpy.data.cameras.new('look');o=bpy.data.objects.new('look',c);s.collection.objects.link(o);s.camera=o
 c.lens=60;c.clip_end=500;o.location=V(target)+d*size*1.85;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();s.render.resolution_x,s.render.resolution_y=px;s.render.resolution_percentage=100;s.cycles.samples=spp;s.render.filepath=WORK+'/'+name+'.png';bpy.ops.render.render(write_still=True);bpy.data.objects.remove(o)
def play(name):
 for o in list(bpy.data.objects):
  if o.animation_data:
   for t in o.animation_data.nla_tracks:t.mute=t.name!=name
def shrink(r,k):
 # even resize of a finished part, clips included, so nothing carries a scale
 done=set()
 for o in r.children_recursive:
  o.location=o.location*k
  if o.type=='ARMATURE':o.data.transform(Matrix.Scale(k,4))
  if o.type=='MESH':
   for v in o.data.vertices:v.co*=k
  ad=o.animation_data
  for t in (ad.nla_tracks if ad else ()):
   for s in t.strips:
    if s.action in done:continue
    done.add(s.action)
    for fc in curves(s.action):
     if fc.data_path.endswith('location'):
      for q in fc.keyframe_points:q.co.y*=k;q.handle_left.y*=k;q.handle_right.y*=k
def bumper_arms(sg):
 # bracket for the place on the front bumper. sg: +1 when the car is on the part's +Y side
 b=B()
 for x in(-.15,.15):
  b.tube([(x,-sg*.10,-.013),(x,sg*.20,-.013),(x,sg*.235,-.045)],.022,'steel',8,ends=True);b.ring((0,0,0),.068,.020,'chrome',14,6,M=frame(Y,Z,X,(x,sg*.23,-.112)))
 return b
def hitch_arms():
 # bracket for the place on the rear bumper: two arms back to the bumper bar, 0.55 m away on the part's -Y side
 b=B()
 for x in(-.15,.15):b.tube([(x,.12,-.013),(x,-.40,-.013),(x,-.545,-.020)],.024,'steel',8,ends=True);b.ring((0,0,0),.066,.020,'chrome',14,6,M=frame(Y,Z,X,(x,-.60,-.020)))
 return b

# ---- additions for the last four
def reach(S,E,H,S1,H1,pole=(0,0,-1)):
 # movement of the upper and lower arm (or leg) when the shoulder is at S1 and the hand at H1. S, E, H: joints at rest. Stretches if it has to
 S,E,H,S1,H1,pole=[V(a) for a in(S,E,H,S1,H1,pole)];a,b=(E-S).length,(H-E).length;d=H1-S1;L=max(1e-4,d.length);u=d/L;k=max(1,L/(a+b)*1.0001);a1,b1=a*k,b*k;L=max(L,abs(a1-b1)+1e-4)
 x=(a1*a1-b1*b1+L*L)/(2*L);h=sqrt(max(0,a1*a1-x*x));p=pole-u*pole.dot(u);p=p.normalized() if p.length>1e-4 else u.orthogonal().normalized();E1=S1+u*x+p*h
 def seg(P,Q,P1,Q1):
  d0,d1=(Q-P),(Q1-P1);r=d0.rotation_difference(d1).to_matrix().to_4x4();f=d1.length/d0.length;w=d0.normalized();st=Matrix.Scale(f,4,w);return Matrix.Translation(P1)@r@st@Matrix.Translation(-P)
 return seg(S,E,S1,E1),seg(E,H,E1,H1)
def walls(b,pts,depth,th,sw,y=0,edge=None,er=.012):
 # upright walls along an outline in x,z, open to the front
 n=len(pts)
 for i in range(n):
  p,q=V(pts[i]),V(pts[(i+1)%n]);d=q-p;b.box((d.length+th*.9,depth,th),sw,th*.3,T(((p.x+q.x)/2,y,(p.y+q.y)/2),(0,-degrees(atan2(d.y,d.x)),0)),1)
 if edge:b.tube([(p[0],y-depth/2,p[1]) for p in pts],er,edge,7,closed=True,up=Y)
def puff(b,pts,sw,n=9,l=6):[b.ball(p[:3],p[3],sw,n,l) for p in pts]
def spikes(b,c,r,n,l,w,sw,keep=lambda d:True,lean=(0,0,.15),seed=1,sides=5):
 # tufts of fur that stand away from a round body
 q=random.Random(seed);c=V(c);r=r if isinstance(r,tuple) else (r,)*3
 for i in range(n):
  z=1-2*(i+.5)/n;a=i*2.399963;s=sqrt(1-z*z);d=V((s*cos(a),s*sin(a),z))
  if not keep(d):continue
  p=c+V((d.x*r[0],d.y*r[1],d.z*r[2]))*.93;o=(d+V(lean)+V((q.uniform(-.16,.16),q.uniform(-.16,.16),q.uniform(-.1,.1)))).normalized();k=q.uniform(.8,1.2);b.tube([p,p+o*l*.5*k,p+o*l*k],[w,w*.62,w*.04],sw if isinstance(sw,str) else sw[i%len(sw)],sides,cap=False)
def outward(ob):
 # recalculate normals of an open cloth so that they point away from its middle
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(ob.data);bm.free()
