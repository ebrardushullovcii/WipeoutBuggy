import bpy,os,math,json,random
from math import *
from mathutils import Vector as V, Matrix as M, Euler,Quaternion
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.render.fps=24;s.frame_end=48
atlas,profile=json.load(open('source/regions.json'))
mat=bpy.data.materials.new('Nitro | Racing silk, silver and wool');mat.use_nodes=True
tree=mat.node_tree;bs=tree.nodes.get('Principled BSDF')
for i,key in enumerate(['Paint','ORM']):
 n=tree.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(os.path.abspath('source/Nana_'+key+'.png'));n.image.pack();n.location=(-700,270-380*i)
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
H=929;offset=H*Z
group='Face'
def cheeks(v,t,i):
 x=abs(v.x);z=v.z
 def g(a,b,c,d):return exp(-((x-a)/c)**2-((z-b)/d)**2)
 if abs(t)<1.53:
  # Apple cheeks, paired folds and a soft second chin.
  v.y+=-24*g(137,-52,45,37)-9*g(155,-102,59,37)+6*g(108,-88,15,23)-8*g(0,-142,55,18)+6*g(0,-161,63,7)
 return v
body(profile,'face',44,vs=[(r[0]+192)/383 for r in profile],extra=cheeks)
ball((0,-186,-39),(42,39,32),'nose',16,8)
ball((-6,-217,-27),(19,5,7),'tan',9,4)
for d in (-1,1):
 ball((d*24,-213,-55),(8,4,5),'line',8,4)
 ball((d*205,-12,-44),(32,24,43),'tan',10,6)
 ball((d*216,-30,-43),(16,10,27),'coral',8,5)
 ball((d*215,-39,-60),17,'pearl',10,6)
 ball((d*217,-36,-78),10,'gold',7,4)
 ball((d*219,-38,-100),(19,18,22),'pearl',10,6)
group='Goggles'
for d in (-1,1):
 C=V((d*76,-174,18));Q=R('Z',d*19)
 def at(x,y,z):return C+Q@V((d*x*.88,y,z*.81))
 # eyes
 ball(at(-4,-1,0),(52,35,45),'lash',16,9,Q)
 ball(at(-5,-14,-5),(47.52,36,41.31),'white',18,10,Q)
 # inlaid iris curved over cornea
 eyes=[]
 for h in [0,.4,.72,1]:
  rr=[]
  for j in range(20):
   a=d*j*tau/20;x=-9+32*h*cos(a);z=3+35*h*sin(a)
   rr.append((vert(at(x-5,-15.7-36*sqrt(max(0,1-(x/54)**2-(z/51)**2)),z-5)),(.5+d*h*.5*cos(a),.5+h*.5*sin(a))))
   if not h:break
  eyes.append(rr)
 for l in range(3):
  for j in range(20):
   row={eyes[u][w%len(eyes[u])][0]:eyes[u][w%len(eyes[u])][1] for u,w in [(l,j-1),(l+1,j-1),(l+1,j),(l,j)]}
   face(list(row),'iris',list(row.values()))
 for j in range(2):tube([at(26,-31,32-j*11),at(49,-26,38-j*12),at(61,-23,52-j*13)],[6,5,0],'lash',5,Y)
 # shaped cat-eye frames
 def lens(a,r,y):
  x=cos(a);z=sin(a);wing=max(0,x*.8+z*.6)**10
  return at((76*x+15*wing)*r,y+7*x*x,(69*z+6*x+9*wing)*r)
 ang=[d*tau*i/24 for i in range(24)]
 idx=[]
 for r,y in [(1.12,6),(1.15,-15),(1.12,-31),(1.06,-37),(.94,-37),(.88,-33),(.86,-22),(.86,2)]:
  idx.append([vert(lens(a,r,y)) for a in ang])
 for j,c in enumerate(['deep','teal','gold','lemon','gold','deep','ink','deep']):
  for i in range(24):
   b=(j+1)%8
   face([idx[j][i-1],idx[j][i],idx[b][i],idx[b][i-1]],c)
 # lens shine on inner rim
 tube([lens(a,.83,-38) for a in [1.83,2,2.2,2.36]],[0,3,3,0],'glass',5,Y)
 for j in range(2):ball(lens(.38+j*.15,1.016,-38),3.7,'cream',6,4)
 # eyebrows
 h=10 if d<0 else -2
 tube([at(-61,-15,66-h),at(-39,-17,84+h*.3),at(-9,-15,101+h),at(29,-8,102+h),at(60,0,79+h)],[(3,4),(10,11),(12,13),(9,10),(0,0)],'brow',8,Y)
 tube([at(65,-8,4),at(93,13,3),at(113,35,1)],[(22,13),(24,16),(22,13)],['teal','gold'],8,Z)
tube([(-22,-210,11),(-12,-219,17),(0,-222,19),(12,-219,17),(22,-210,11)],10,'teal',9,Y)
ball((0,-230,18),(8,4,7),'gold',8,4)
group='Coiffure'
ball((0,38,35),(209,185,182),'root',20,11)
# strap across the back
for d in [-1,1]:
 for i in range(18):
  f=[];tex=[]
  for j,k in [(i,0),(i+1,0),(i+1,1),(i,1)]:
   a=(j/18)*2.27-.699
   f.append(vert((d*221*cos(a),12+221*sin(a),-5+46*k)));tex.append((j/18,k))
  face(f,'check',tex,d<0)
def lock(ps,rs,ref=Y,n=10,ws=None,streak=True):
 tube(ps,rs,'frost',n,ref,ws)
 if streak:
  path=[]
  for i,(p,r) in enumerate(zip(ps,rs)):
   d=norm(V(ps[min(i+1,len(ps)-1)])-V(ps[max(i-1,0)]))
   ref=norm(ref-d*d.dot(ref));path.append(V(p)-ref*(r[0] if type(r)==tuple else r)*.965)
  tube(path,[5*sin(pi*i/(len(path)-1)) for i in range(len(path))],'silver',5,ref,ws)
exec(open('source/hair.py').read())
offset=Z*0
exec(open('source/body.py').read())
exec(open('source/rig.py').read())
