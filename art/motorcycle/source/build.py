"""Build the Scorchfin in mm, convert once to Blender metres."""
import bpy,os,sys,json,random
from math import *
from mathutils import Vector as V, Matrix as M
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene
s.unit_settings.system='METRIC'
s.render.fps=24
s.frame_end=48
atlas=json.load(open('source/atlas.json'))
mats=[]
def material(name):
 m=bpy.data.materials.new(name);m.use_nodes=True;mats.append(m)
 return m.node_tree,m.node_tree.nodes.get('Principled BSDF')
tree,bs=material('Scorchfin | Baked enamel and hardware')
for i,key in enumerate(['Scorchfin','Scorchfin_ORM']):
 n=tree.nodes.new('ShaderNodeTexImage')
 n.image=bpy.data.images.load(os.path.abspath('source/'+key+'.png'));n.image.pack()
 n.location=(-720,270-380*i)
 if not i:tree.links.new(n.outputs[0],bs.inputs[0])
 else:
  n.image.colorspace_settings.name='Non-Color'
  sp=tree.nodes.new('ShaderNodeSeparateColor');sp.location=(-390,-150);tree.links.new(n.outputs[0],sp.inputs[0])
  for j,name in enumerate(['Roughness','Metallic']):tree.links.new(sp.outputs[j+1],bs.inputs[name])
for name,rgb,power in [('Daylights',(1,.84,.51,1),4),('Igniter',(1,.054,.003,1),5),('Core',(1,.38,.009,1),6),('Instruments',(.05,1,.89,1),2)]:
 _,b=material('Scorchfin | '+name)
 b.inputs['Base Color'].default_value=rgb
 b.inputs['Emission Color'].default_value=rgb
 b.inputs['Emission Strength'].default_value=power
X,Y,Z,O=[V(v) for v in [(1,0,0),(0,1,0),(0,0,1),(0,0,0)]]
def rot(a,t):return M.Rotation(radians(t),3,a)
def pw(x,k):return copysign(abs(x)**k,x)
def frame(axis,ref=None):
 n=V(axis).normalized()
 if ref==None:ref=X if abs(n.x)<.95 else Y
 a=(ref-n*ref.dot(n)).normalized()
 return a,n.cross(a),n
parts={}
def group(name,at=O,parent=None):
 global verts,faces,uvs,smooth,mat
 verts=[];faces=[];uvs=[];smooth=[];mat=[]
 parts[name]=(V(at),parent,verts,faces,uvs,smooth,mat)
def vert(p):
 verts.append(V(p));return len(verts)-1
def face(idx,c,uv=None,sm=True,flip=False):
 if c==None:return
 if uv==None:
  a,b,o=[verts[i] for i in idx[:3]]
  axis=max(range(3),key=lambda i:abs((a-o).cross(b-o)[i]))
  uv=[((verts[i][(axis+1)%3]%1730)/1730,(verts[i][(axis+2)%3]%1730)/1730) for i in idx]
 if flip:idx=idx[::-1];uv=uv[::-1]
 faces.append(idx);smooth.append(sm);mat.append(c if isinstance(c,int) else 0)
 x,y,w,h=atlas.get(c,atlas['cream'])
 uvs.extend([((x+u*w)/2048,1-(y+v*h)/2048) for u,v in uv])
def grid(rows,c,wrap=True,cap=True,sm=True,flip=False,uv=None):
 n=len(rows[0]);nx=n if wrap else n-1;ny=len(rows)-1
 inds=[[vert(v) for v in row] for row in rows]
 for j in range(ny):
  for i in range(nx):
   seq=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
   col=c(i,j) if callable(c) else c[j] if isinstance(c,list) else c
   face([inds[b][a%n] for a,b in seq],col,[uv(a,b) for a,b in seq] if uv else None,sm,flip)
 if cap:
  for j in (0,ny):
   col=c(0,max(0,j-1)) if callable(c) else c[max(0,j-1)] if isinstance(c,list) else c
   face(inds[j],col,sm=False,flip=(j==0)!=flip)
def ring(p,a,b,n=16,k=1):
 return [V(p)+a*pw(cos(t*tau/n),k)+b*pw(sin(t*tau/n),k) for t in range(n)]
def spin(p,axis,profile,c,n=24,cap=True,ref=None,k=1,sm=True):
 a,b,u=frame(axis,ref)
 grid([ring(V(p)+u*l,a*r,b*r*v[0] if v else b*r,n,k) for l,r,*v in profile],c,cap=cap,sm=sm)
def rod(p,q,r,c,n=12,e=0,ref=None,k=1):
 p,q=V(p),V(q);v=q-p;d=v.length
 profile=[(0,r),(d,r)] if not e else [(0,r-e),(e,r),(d-e,r),(d,r-e)]
 spin(p,v,profile,c,n,ref=ref,k=k)
def pipe(ps,r,c,n=10,ref=X):
 ps=list(map(V,ps));rows=[]
 for j,p in enumerate(ps):
  a,b,_=frame(ps[min(j+1,len(ps)-1)]-ps[max(j-1,0)],ref)
  rad=r[j] if isinstance(r,list) else r
  rows.append(ring(p,a*rad,b*rad,n))
 grid(rows,c)
def tor(p,axis,r,h,c,n=32,m=6):
 spin(p,axis,[(h*sin(tau*i/m),r+h*cos(tau*i/m)) for i in range(m+1)],c,n,False)
def box(p,d,c,e=0,Q=M.Identity(3)):
 a,b,h=[z*.5 for z in d];e=min(e,a*.85,b*.85,h*.85)
 def row(z,w):
  return [V(p)+Q@V((x,y,z)) for x,y in [(a-e,b-w),(-a+e,b-w),(-a+w,b-e),(-a+w,-b+e),(-a+e,-b+w),(a-e,-b+w),(a-w,-b+e),(a-w,b-e)]]
 if e:rows=[row(-h,e*.815),row(-h+e,0),row(h-e,0),row(h,e*.815)]
 else:rows=[row(z,0)[::2] for z in (-h,h)]
 grid(rows,c,sm=False)
def beam(p,q,w,h,c,e=6,ref=X):
 a,b,u=frame(V(q)-V(p),ref)
 box((V(q)+V(p))*.5,(w,h,(V(q)-V(p)).length),c,e,M((a,b,u)).transposed())
def bolt(p,n,r=10):
 p=V(p);n=V(n).normalized()
 rod(p,p+n*r*.52,r,'chrome',6);rod(p+n*r*.52,p+n*r*.58,r*.52,'rim',6)
def disc(p,u,v,c,n=32):
 ids=[vert(a)for a in ring(p,u,v,n)]
 ctr=vert(p)
 def uv(i):return (.5+.5*cos(tau*i/n),.5-.5*sin(tau*i/n))
 for i in range(n):face([ctr,ids[i-1],ids[i]],c,[(.5,.5),uv(i-1),uv(i)],False)
def label(p,u,v,c):
 grid([[V(p)+u*i+v*j for i in [-1,1]] for j in [-1,1]],c,False,False,False,uv=lambda i,j:(i,1-j))
def loft(rows,c,n=32,k=.77,art=False):
 # Starboard seam, Y stations. Top and bottom poles mirror the artwork.
 def uv(i,j):
  t=(i/n+.25)%1
  return ((rows[j][0]-rows[0][0])/(rows[-1][0]-rows[0][0]),(.5+(.5-abs(2*t-1))*.99))
 grid([ring((0,y,z),X*w,-Z*h,n,k) for y,z,w,h in rows],c,uv=uv if art else None)
def build():
 objects={}
 for name,(at,parent,v,f,t,shade,slots) in parts.items():
  if not v:
   ob=bpy.data.objects.new(name,None);ob.empty_display_size=.11
  else:
   me=bpy.data.meshes.new(name);me.from_pydata([(p-at)*.001 for p in v],[],f);me.update()
   ob=bpy.data.objects.new(name,me)
   ids=sorted(set(slots))
   for i in ids:me.materials.append(mats[i])
   me.polygons.foreach_set('material_index',[ids.index(i) for i in slots])
   me.polygons.foreach_set('use_smooth',shade)
   me.uv_layers.new(name='Livery').data.foreach_set('uv',[a for uv in t for a in uv])
   print(name,len(me.loop_triangles))
  if parent:ob.parent=objects[parent]
  ob.location=(at-(parts[parent][0] if parent else O))*.001
  s.collection.objects.link(ob);objects[name]=ob
 print('BIKE TRIS',sum(len(ob.data.loop_triangles) for ob in objects.values() if ob.type=='MESH'))
 return objects
root='Scorchfin_Lean'
steer='Steer'
fork='Slider'
rear='Swingarm'
F=V((0,-985,410));B=V((0,845,495));D=V((0,.445,.896)).normalized()
pivot=V((0,178,548))
group(root)
group(steer,F+D*730,root)
group(fork,F+D*320,steer)
group(rear,pivot,root)
def resume(name):
 global verts,faces,uvs,smooth,mat
 verts,faces,uvs,smooth,mat=parts[name][2:]
for src in ['wheels','frame','panels']:
 exec(open('source/'+src+'.py').read())
objects=build()
objects[steer]['axis_local']=list(D)
objects[fork]['axis_local']=list(D)
for n in [root,rear,'FrontWheel','RearWheel']:
 objects[n]['axis_local']=list(Y if n==root else X)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  sp=a.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='MATERIAL'
  sp.region_3d.view_distance=3.5;sp.region_3d.view_location=(0,0,.72)
  sp.region_3d.view_rotation=V((3,4,-1.3)).to_track_quat('-Z','Y')
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('motorcycle.blend'),compress=True)
if os.getenv('EXPORT'):bpy.ops.export_scene.gltf(filepath=os.path.abspath('motorcycle.glb'),export_format='GLB',export_extras=True)
