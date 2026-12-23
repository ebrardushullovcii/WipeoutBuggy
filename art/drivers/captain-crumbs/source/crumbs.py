import bpy,os,math,json,random
from math import *
from mathutils import Vector as V, Matrix as M, Euler,Quaternion
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.unit_settings.system='METRIC';s.render.fps=24;s.frame_end=48
atlas,profile=json.load(open('source/regions.json'))
mat=bpy.data.materials.new('Crumbs | Dress whites and brass');mat.use_nodes=True
tree=mat.node_tree;bs=tree.nodes.get('Principled BSDF')
for i,key in enumerate(['Paint','ORM']):
 n=tree.nodes.new('ShaderNodeTexImage');n.image=bpy.data.images.load(os.path.abspath('source/Captain_'+key+'.png'));n.image.pack();n.location=(-700,270-380*i)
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
 verts.append((basis@V(p)+offset)*.001);weights.append(w or bn);tags.append(group);return len(verts)-1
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
H=813
basis=I;offset=Z*H;group='Plumage'
bind={'root':(Z*0,Z*110,None),'pelvis':(Z*318,Z*461,'root'),'breast':(Z*461,Z*606,'pelvis'),'neck':(Z*606,Z*698,'breast'),'head':(Z*H,Z*926,'neck')}
body(profile,'face',32,vs=[(r[0]+162)/328 for r in profile])
for d in [-1,1]:
 for i,pts in enumerate([[(156,-33,-64),(200,-26,-61),(231,6,-49),(249,28,-24)],[(146,-17,-98),(188,-4,-93),(212,22,-82),(229,39,-66)],[(147,13,-96),(178,16,-108),(203,39,-102)]]):
  tube([(x*d,y,z)for x,y,z in pts],[(38,36),(32,29),(19,16),0] if i<2 else [25,19,0],'tuft',9,Y)
from mathutils.bvhtree import BVHTree
skin=BVHTree.FromPolygons(verts,faces)
group='Eyes'
for d,sd in [(-1,'.R'),(1,'.L')]:
 C=V((d*82,-133,15))
 B=R('Z',d*23)
 bn='orbit'+sd
 bind[bn]=(offset+C,offset+C+Z*54,'head')
 # Continuous white of the eye, dark lash line and orbital skin
 socket=[(0,0,31),(58,61,23),(74,78,14),(77,81,5),(76,80,0),(73,77,-4),(70,74,-5),(68,72,-5),(67,71,-8),(64,68,-15),(59,62,-22),(51,54,-29),(42,44,-34),(31,33,-38),(19,20,-41),(0,0,-43)]
 rings([(C+B@Y*y,B@X*x,Z*z)for x,z,y in socket],['gum','orange','orange','orange','orange','charcoal','charcoal','charcoal']+['white']*7,28)
 bn='eye'+sd
 bind[bn]=(offset+C,offset+C-Y*60,'orbit'+sd)
 P=C+B@V((-d*14,0,-2))
 # gently domed irises
 prev=None
 for r in [0,.59,.91,1]:
  row=[]
  for j in range(24):
   t=tau*j/24
   dx=cos(t)*r*43;dz=sin(t)*r*47
   dy=-43*sqrt(max(0,1-((dx-14*d)/68)**2-((dz-2)/72)**2))-3-2*(1-r*r)
   row.append(vert(P+B@V((dx,dy,dz))))
   if not r:break
  if prev:
   for j in range(24):
    vv={}
    for ids,h,k in [(prev,j,pr),(row,j,r),(row,j+1,r),(prev,j+1,pr)]:
     vv[ids[h%len(ids)]]=(.5+.5*k*cos(tau*h/24),.5+.5*k*sin(tau*h/24))
    face(list(vv),'iris',list(vv.values()))
  prev=row;pr=r
 bn='brow'+sd;bind[bn]=(C+offset+Z*54,C+offset+X*d*60+Z*63,'head')
 high=1 if d==1 else 0
 tube([(x*d,y,z+high*h)for x,y,z,h in [(15,-170,41,19),(27,-175,40,25),(56,-176,52,24),(94,-160,65,24),(124,-137,72,16),(148,-109,66,4),(163,-91,64,-9)]],[(4,6),(12,14),(15,17),(16,16),(13,12),(9,9),0],'charcoal',9,Y,k=.76)
 bn='head'
group='Bill'
# Lengthwise stations from the smile dimples out to the hook.
beak=[(110,72,-38,21,21,10),(138,99,-47,35,25,21),(158,96,-55,44,26,21),(179,87,-62,53,30,17),(210,71,-71,54,31,10),(251,58,-76,51,30,6),(289,49,-73,49,29,4),(314,42,-72,43,24,2),(336,32,-76,32,15,1),(351,18,-81,17,6,0),(356,3,-88,3,0,0)]
for layer in range(3):
 rows=[]
 if layer==2:bn='jaw';bind[bn]=(offset+V((0,-123,-60)),offset+V((0,-241,-79)),'head')
 for i,(y,w,z,h,l,curve) in enumerate(beak):
  if layer==2 and i>8:break
  row=[]
  for j in range(20):
   a=tau*j/20
   x=cos(a);q=sin(a)
   seam=z+curve*x*x
   if layer==0:p=(x*w,-y,seam+max(0,q)**.91*h+min(0,q)*6)
   if layer==1:p=(x*w*.975,-y+2,seam-5+q*8)
   if layer==2:p=(x*w*.93,-y,seam-10+min(0,q)*l+max(0,q)*6)
   row.append(vert(p))
  rows.append(row)
  if i:
   for j in range(20):
    c=['bill','black','boot'][layer]
    if layer==2 and 5<=i<=7 and j>=11 and j<19:c='spot'
    face([rows[-2][j],rows[-2][(j+1)%20],row[(j+1)%20],row[j]],c,[(i/11,max(.01,sin(tau*k/20)*.5+.5))for k in [j,j+1,j+1,j]])
 face(rows[0],c,flip=True);face(rows[-1],c)
bn='head'
for d in [-1,1]:
 ball((d*45,-213,-28),(6,17,4),'cocoa',10,5,R('Z',d*14)@R('Y',d*29))
 tube([(d*85,-157,-45),(d*102,-141,-34),(d*111,-133,-28),(d*121,-125,-30)],[5,5,4,0],'cocoa',7,Z)
# flecks of bread at the smile
for a,z,r in [(94,-61,4),(111,-63,3.4),(102,-73,2.5),(117,-72,2)]:
 b=skin.ray_cast(V((a,-300,H+z))*.001,Y)[0].y*1000-.12*r
 ball((a,b,z),(r,r*.92,r*1.1),'bread',6,4,k=.72)
group='Contraband'
bn='fry'
# A greedy mouthful of square-cut fries. A single round one with a ketchup tip read as a cigarette.
def cut_fry(ps,w,h,twist=0):
 ps=list(map(V,ps));rows=[]
 for i,p in enumerate(ps):
  d=norm(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)]);b=norm(d.cross(Z));u=b.cross(d)
  q=M.Rotation(radians(twist+4*i),3,d);k=1-.10*(i==len(ps)-1)
  rows.append((p,q@b*w*k,q@u*h*k))
 def quad(pts,out,c,uv):
  n=(pts[1]-pts[0]).cross(pts[2]-pts[0]);ids=[vert(p) for p in pts]
  face(ids,c,uv,flip=n.dot(out)<0)
 L=len(rows)-1
 for a,b in [((-1,1),(1,1)),((1,1),(1,-1)),((1,-1),(-1,-1)),((-1,-1),(-1,1))]:
  for i in range(L):
   (p,x,z),(q,x2,z2)=rows[i],rows[i+1]
   quad([p+x*a[0]+z*a[1],p+x*b[0]+z*b[1],q+x2*b[0]+z2*b[1],q+x2*a[0]+z2*a[1]],x*(a[0]+b[0])+z*(a[1]+b[1]),'fry',[(.08,i/L),(.92,i/L),(.92,(i+1)/L),(.08,(i+1)/L)])
 for i,o in [(0,rows[0][0]-rows[1][0]),(L,rows[-1][0]-rows[-2][0])]:
  p,x,z=rows[i];quad([p-x+z,p+x+z,p+x-z,p-x-z],o,'light',None)
bind[bn]=(offset+V((54,-222,-69)),offset+V((211,-289,-102)),'head')
cut_fry([(44,-214,-66),(92,-238,-66),(142,-258,-58),(188,-272,-44)],12,12,8)
cut_fry([(40,-216,-76),(96,-248,-84),(156,-275,-96),(214,-294,-103)],13,13,-6)
cut_fry([(46,-220,-84),(88,-250,-100),(128,-276,-124),(156,-294,-156)],12,12,14)
cut_fry([(-44,-216,-72),(-86,-240,-80),(-124,-258,-94)],12,12,-10)
frymesh=BVHTree.FromPolygons(verts,faces)
for x,z,r in [(112,-88,3.2),(139,-93,2.8),(166,-98,3.2),(190,-100,2.6),(120,-62,2.8),(158,-53,2.8)]:
 hit=frymesh.ray_cast(V((x,-410,H+z))*.001,Y)[0]
 if hit:
  intersection=hit*1000-offset
  ball(intersection-Y*.2*r,r,'ivory',6,4)
exec(open('source/cap.py').read())
exec(open('source/body.py').read())
print(counts,sum(counts.values()))
me=bpy.data.meshes.new('Captain | Plumage & uniform');me.from_pydata(verts,[],faces);me.update()
o=bpy.data.objects.new('Captain Crumbs',me);s.collection.objects.link(o);me.materials.append(mat)
uv=me.uv_layers.new(name='Dress uniform');uv.data.foreach_set('uv',[v for p in uvs for v in p]);me.polygons.foreach_set('use_smooth',[True]*len(faces))
if os.getenv('BUST'):
 rig=o;rig.animation_data_create();looping=stand=None
else:exec(open('source/rig.py').read())
if os.getenv('RENDER'):exec(open('source/render.py').read())
