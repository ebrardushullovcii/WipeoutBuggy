import bpy,os,math,json,random
from math import *
from mathutils import Vector as V, Matrix as M, Euler,Quaternion
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.render.fps=24;s.frame_end=48
atlas,profile=json.load(open('source/regions.json'))
mat=bpy.data.materials.new('Coconut | Coconut, vinyl and satin');mat.use_nodes=True
tree=mat.node_tree;bs=tree.nodes.get('Principled BSDF')
for i,key in enumerate(['Paint','ORM']):
 n=tree.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(os.path.abspath('source/Coconut_'+key+'.png'));n.image.pack();n.location=(-700,270-380*i)
 if not i:tree.links.new(n.outputs[0],bs.inputs[0])
 else:
  n.image.colorspace_settings.name='Non-Color'
  sp=tree.nodes.new('ShaderNodeSeparateColor');sp.location=(-390,-150);tree.links.new(n.outputs[0],sp.inputs[0])
  for j,name in enumerate(['Roughness','Metallic']):tree.links.new(sp.outputs[j+1],bs.inputs[name])
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1));I=M.Identity(3)
def R(axis,deg):return M.Rotation(radians(deg),3,axis)
def cols(*args):return M(args).transposed()
def pw(x,e):return copysign(abs(x)**e,x)
def mix(a,b,t=.5):return {a:1-t,b:t}
def norm(x):return V(x).normalized()
verts=[];faces=[];uvs=[];weights=[];tags=[];group='';bn='head';offset=V((0,0,0));counts={}
def vert(p,w=None):
 verts.append((V(p)+offset)*.001);weights.append(w or bn);tags.append(group);return len(verts)-1
def face(ids,c,uv=None,flip=False):
 if len(set(ids))<3:return
 if not uv:uv=[(.5,.5)]*len(ids)
 if flip:ids=ids[::-1];uv=uv[::-1]
 x,y,a,b=atlas[c]
 faces.append(ids);uvs.extend([(x+i*a,y+j*b) for i,j in uv]);counts[group]=counts.get(group,0)+len(ids)-2
def rings(rows,c,n=12,k=1,ws=None,vs=None,cap=True,flip=False,extra=None):
 rr=[]
 for i,(p,a,b) in enumerate(rows):
  row=[]
  for j in range(n):
   t=tau*(j/n-.5);v=V(p)+a*pw(sin(t),k)-b*pw(cos(t),k)
   if extra:v=extra(v,t,i)
   row.append(vert(v,ws[i] if ws else None))
   if a.length<.01:break
  rr.append(row)
 for i in range(len(rr)-1):
  for j in range(n):
   d={}
   for l,h in [(i,j),(i,j+1),(i+1,j+1),(i+1,j)]:
    d[rr[l][h%len(rr[l])]]=(h/n,vs[l] if vs else l/(len(rr)-1))
   face(list(d),c[i] if isinstance(c,list) else c,list(d.values()),flip)
 if cap:
  for i in [0,-1]:
   if len(rr[i])>1:face(rr[i],c[i] if isinstance(c,list) else c,flip=(i==0)^flip)
def body(rows,c,n=12,**kw):
 rings([((x,y,z),X*a,Y*b) for z,a,b,y,x in [tuple(r)+(0,)*(5-len(r)) for r in rows]],c,n,**kw)
def ball(p,r,c,n=10,l=6,Q=I,k=1):
 if isinstance(r,(int,float)):r=[r]*3
 a,b,h=r
 rings([(V(p)+Q@Z*h*pw(sin(t),k),Q@X*a*cos(t)**k,Q@Y*b*cos(t)**k) for t in [pi*(i/l-.5) for i in range(l+1)]],c,n,k=k)
def tube(ps,rs,c,n=8,ref=X,ws=None,k=1,cap=True):
 ps=list(map(V,ps));rows=[]
 if type(rs) not in (list,tuple):rs=[rs]*len(ps)
 for i,(p,r) in enumerate(zip(ps,rs)):
  if type(r) not in (list,tuple):r=(r,r)
  d=norm(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)])
  b=norm(d.cross(ref));ref=b.cross(d);rows.append((p,ref*r[0],b*r[1]))
 rings(rows,c,n,k,ws,cap=cap)
def loop(ps,r,c,n=6,axis=Y):
 ps=list(map(V,ps));rows=[]
 for i,p in enumerate(ps):
  d=norm(ps[(i+1)%len(ps)]-ps[i-1]);b=norm(d.cross(axis));rows.append((p,b.cross(d)*r,b*r))
 rings(rows+[rows[0]],c,n,cap=False)
def disc(p,a,b,depth,c,n=18):
 # a cross b points outward
 u=norm(a.cross(b));ix=vert(V(p)+u*depth)
 for i in range(n):
  d=[(cos(q),sin(q)) for q in [tau*i/n,tau*(i+1)/n]]
  face([ix]+[vert(V(p)+a*x+b*y) for x,y in d],c,[(.5,.5)]+[(.5+.5*x,.5+.5*y) for x,y in d])
def flash(p,a,b,c):
 pts=[(-.04,.93),(-.8,-.14),(-.09,-.11),(-.42,-.98),(.79,.21),(.12,.14),(.64,.93)]
 ii=[vert(V(p)+a*x+b*y) for x,y in pts]
 for f in [(0,1,2),(0,2,5),(2,3,4),(2,4,5),(0,5,6)]:face([ii[i] for i in f],c)
H=929
for component in ['body','portrait','hat','rig']:
 exec(compile(open('source/'+component+'.py').read(),component+'.py','exec'))
