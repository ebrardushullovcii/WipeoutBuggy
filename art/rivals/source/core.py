import bpy,math,os,sys,random
from mathutils import Vector as V,Matrix,Euler
from math import *
from colors import *
# Ring, shell and sweep functions adapted from surfers/source/build.py
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
bones={};parts=[];verts=[];faces=[];uvs=[];ids=[];weights=[];bone='head'
def bn(n,p,q,parent=None):bones[n]=(V(p),V(q),parent);return n
def mix(a,b,r):return {a:1-r,b:r}
def vtx(p,w=None):verts.append(V(p));weights.append(w or bone);return len(verts)-1
def f(inds,m,uv=None,flip=False):
 faces.append(inds[::-1] if flip else inds);ids.append(m)
 if uv is None:uv=[(.5,.5)]*len(inds)
 uvs.append(uv[::-1] if flip else uv)
def powr(x,k):return copysign(abs(x)**k,x)
def loft(rows,m,n=12,cap=True,power=1,vs=None,ws=None,uvfun=None):
 # center, horizontal radius vector, depth vector
 rings=[];vs=vs if vs is not None else [i/(len(rows)-1) for i in range(len(rows))]
 for i,(c,u,v) in enumerate(rows):
  k=power[i] if isinstance(power,list) else power
  ring=[vtx(V(c)+V(u)*powr(sin(j*tau/n-pi),k)-V(v)*powr(cos(j*tau/n-pi),k),ws[i] if ws else None) for j in range(n)] if V(u).length>.00001 else [vtx(c,ws[i] if ws else None)]
  rings.append(ring)
 def at(i,j):
  ix=rings[i][j%len(rings[i])]
  return ix,(uvfun(verts[ix]) if uvfun else (j/n,vs[i]))
 for i in range(len(rows)-1):
  for j in range(n):
   q=[at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)];q=list(dict(q).items());f([a for a,b in q],m[i] if type(m)==list else m,[b for a,b in q])
 if cap:
  for i in [0,-1]:
   if len(rings[i])>1:f(rings[i],m[i] if type(m)==list else m,flip=i==0)
def body(rows,m,n=12,k=1,w=None,vs=None):
 loft([((x,y,z),X*a,Y*b) for z,a,b,y,x in [tuple(r)+(0,)*(5-len(r)) for r in rows]],m,n,power=k,ws=w,vs=vs)
def ball(c,r,m,n=10,l=6,rot=None,k=1):
 if type(r) in (int,float):r=(r,)*3
 R=Euler(rot).to_matrix() if type(rot)==tuple else rot if rot is not None else Matrix.Identity(3)
 a,b,h=[R.col[i]*v for i,v in enumerate(r)]
 rows=[]
 for i in range(l+1):
  t=i*pi/l-pi/2;j=powr(max(cos(t),0),k);rows.append((V(c)+h*powr(sin(t),k),a*j,b*j))
 loft(rows,m,n,power=k)
def tube(path,r,m,n=8,axis=None,k=1,w=None,vs=None):
 pts=list(map(V,path));rows=[]
 if type(r) in (float,int):r=[r]*len(pts)
 for i,(p,a) in enumerate(zip(pts,r)):
  d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  if i==0:u=V(axis) if axis is not None else (X if abs(d.x)<.85 else Y)
  v=d.cross(u).normalized();u=v.cross(d).normalized()
  a,b=a if type(a)==tuple else (a,a)
  rows.append((p,a*u,b*v))
 loft(rows,m,n,power=k,ws=w,vs=vs)
def span(a,b,r,m,n=10,**kw):
 tube([V(a).lerp(V(b),t) for t,v in r],[v for t,v in r],m,n,**kw)
def trim(a,b,r,h,m,n=12,k=1):
 d=(V(b)-V(a)).normalized();p=V(a)
 span(p-d*h/2,p+d*h/2,[(0,r*.93),(.18,r),(.82,r),(1,r*.93)],m,n,k=k)
def ovalband(z,x,y,h,m,cy=0,n=16,k=1):
 body([(z+u*h,x*a,y*a,cy) for u,a in [(-.5,.97),(-.35,1),(.35,1),(.5,.97)]],m,n,k)
def smoothpath(pts,widths):
 points=[];r=[]
 for i in range(len(pts)-1):
  a,b,c,d=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,len(pts)-1)]
  points.extend([b,b*.5625+c*.5625-a*.0625-d*.0625]);r.extend([widths[i],(widths[i]+widths[i+1])*.5])
 return points+[pts[-1]],r+[widths[-1]]
def spin(name,x=0,y=0,z=0):
 p=arm.pose.bones[name];m=p.bone.matrix_local.to_3x3()
 p.rotation_quaternion=(m.transposed()@Euler(tuple(radians(i) for i in (x,y,z))).to_matrix()@m).to_quaternion()
def paint_material():
 global mat
 mat=bpy.data.materials.new(name+' | salt & enamel');mat.use_nodes=True
 t=mat.node_tree;n=t.nodes['Principled BSDF']
 for tag,y in [('paint',350),('orm',-30)]:
  node=t.nodes.new('ShaderNodeTexImage');node.location=(-720,y);node.image=bpy.data.images.load(os.path.abspath('source/maps/'+name+'-'+tag+'.png'));node.image.pack()
  if tag=='paint':t.links.new(node.outputs[0],n.inputs[0])
  else:
   node.image.colorspace_settings.name='Non-Color'
   sep=t.nodes.new('ShaderNodeSeparateColor');sep.location=(-365,-60);t.links.new(node.outputs[0],sep.inputs[0]);t.links.new(sep.outputs[1],n.inputs['Roughness']);t.links.new(sep.outputs[2],n.inputs['Metallic'])
def empty(tag,par=None,p=(0,0,0)):
 ob=bpy.data.objects.new(name+'_'+tag,None);col.objects.link(ob);ob.parent=par;ob.location=p;ob.empty_display_size=.14;return ob
def mesh(tag,p=(0,0,0),parent=None,rider=False):
 global verts,faces,uvs,ids,weights,count
 me=bpy.data.meshes.new(name+'_'+tag);me.from_pydata([v-V(p) for v in verts],[],faces);me.update()
 ob=bpy.data.objects.new(me.name,me);col.objects.link(ob);ob.location=p;ob.parent=parent
 me.materials.append(mat);me.polygons.foreach_set('use_smooth',[True]*len(faces))
 uv=me.uv_layers.new(name='Beach')
 arr=[]
 for id,patch in zip(ids,uvs):
  x,y,w,h=rects[id]
  for u,v in patch:arr.extend([(x+6+u*(w-12))/2048,1-(y+h-6-v*(h-12))/1216])
 uv.data.foreach_set('uv',arr)
 if rider:
  groups={b:ob.vertex_groups.new(name=b) for b in bones}
  for i,w in enumerate(weights):
   for k,t in (w if isinstance(w,dict) else {w:1}).items():
    if t>0:groups[k].add([i],t,'REPLACE')
  mod=ob.modifiers.new('Skin','ARMATURE');mod.object=arm
 assert not me.validate(verbose=True)
 nt=sum(len(f)-2 for f in faces);count+=nt
 print('GEOMETRY',ob.name,nt)
 verts=[];faces=[];uvs=[];ids=[];weights=[]
 return ob
def rod(a,b,r,m='gun',n=8):
 tube([a,b],r,m,n)
def band(a,d,r,h,m,n=12):
 trim(a,V(a)+V(d),r,h,m,n)
def ring(c,u,v,r,m,n=20,l=6):
 c,u,v=map(V,(c,u,v))
 axis=u.cross(v).normalized()
 rows=[]
 for j in range(n+1):
  t=j*tau/n;out=u*cos(t)+v*sin(t)
  rows.append((c+out,axis*r,out.normalized()*r))
 loft(rows,m,l,cap=False)
def coin(c,u,v,m,n=24):
 c,u,v=map(V,(c,u,v));a=vtx(c)
 pts=[(vtx(c+u*cos(i*tau/n)+v*sin(i*tau/n)),(.5+.5*cos(i*tau/n),.5+.5*sin(i*tau/n))) for i in range(n)]
 for i in range(n):f([a,pts[i-1][0],pts[i][0]],m,[(.5,.5),pts[i-1][1],pts[i][1]])
def flower(p,r,c='cream',rot=0):
 p=V(p)
 for j in range(5):
  t=tau*j/5+rot
  ball(p+V((sin(t),0,cos(t)))*r*.5,(.33*r,.17*r,.54*r),c,8,5,(0,t,0))
 ball(p-Y*r*.12,.28*r,'yellow',9,5)
def block(p,r,m,k=.36,n=12,l=6,rot=None):ball(p,r,m,n,l,rot,k)
def arc(path,w,m,n=8,axis=None):
 path,w=smoothpath(list(map(V,path)),w);tube(path,w,m,n,axis)
def R(t):return Matrix.Rotation(t,3,'Z')
def rig():
 global arm
 data=bpy.data.armatures.new(name+'_skeleton');arm=bpy.data.objects.new(name+'_Rider',data);col.objects.link(arm);arm.parent=pair
 bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for tag,(p,q,parent) in bones.items():
  b=data.edit_bones.new(tag);b.head=p;b.tail=q
  if parent:
   b.parent=data.edit_bones[parent];b.use_connect=(b.parent.tail-p).length<.00001
 bpy.ops.object.mode_set(mode='OBJECT');arm.select_set(False);data.display_type='STICK'
