# Mesh kit. Primitives follow the water cannon's build.py, extended with several material sheets, curved panels and variable sweeps.
import bpy,os,sys,math,random
from mathutils import Vector as V,Matrix
from math import *
SRC=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
D=os.path.dirname(SRC)
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));O=V((0,0,0))
aqua,orange,red,ivory,blue,rub,steel,gold,wood,rope,deep,tread,yellow,hazard,mint,pine=range(16)
badge,dial,danger,logo,wrench,garage,chevron,spiral,tools,screen,bandaid,checker,iris,drive,clear,duckeye=range(16,32)
wside,wsurf,wjet,foam,glass,warm,cool=range(32,39)
MATS=[]
def slot(m):return 0 if m<16 else 1 if m<32 else 2 if m<36 else 3 if m==36 else m-33
def materials():
 def tex(m,f,data=False,x=-700,y=200):
  t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.get(f) or bpy.data.images.load(SRC+'/maps/'+f);t.location=(x,y)
  if not t.image.packed_file:t.image.pack()
  if data:t.image.colorspace_settings.name='Non-Color'
  return t
 def new(n):
  m=bpy.data.materials.new(n);m.use_nodes=True;return m,m.node_tree.nodes['Principled BSDF'],m.node_tree.links.new
 for n in ['Enamel','Signs']:
  m,b,l=new('M_HighTide_'+n);l(tex(m,n+'.png').outputs[0],b.inputs[0])
  sp=m.node_tree.nodes.new('ShaderNodeSeparateColor');sp.location=(-350,-150);l(tex(m,n+'_ORM.png',True,-700,-150).outputs[0],sp.inputs[0])
  l(sp.outputs[1],b.inputs['Roughness']);l(sp.outputs[2],b.inputs['Metallic']);MATS.append(m)
 m,b,l=new('M_HighTide_Water');t=tex(m,'Water.png');l(t.outputs[0],b.inputs[0]);l(t.outputs[0],b.inputs['Emission Color'])
 b.inputs['Emission Strength'].default_value=.28;b.inputs['Roughness'].default_value=.14;MATS.append(m)
 m,b,l=new('M_HighTide_Glass');t=tex(m,'Glass.png');l(t.outputs[0],b.inputs[0]);l(t.outputs[1],b.inputs['Alpha']);b.inputs['Roughness'].default_value=.06
 m.surface_render_method='BLENDED';m.use_transparency_overlap=False;MATS.append(m)
 for n,c,e in [('LampWarm',(1,.67,.25),5),('LampAqua',(.12,.85,1),2.6)]:
  m,b,l=new('M_HighTide_'+n);b.inputs[0].default_value=(*c,1);b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;MATS.append(m)
def frame(d):
 w=V(d).normalized();u=(Y if abs(w.x)>.93 else X);v=w.cross(u).normalized();return v.cross(w),v,w
def rd(a):a=radians(a);return V((sin(a),-cos(a),0))     # radial, degrees from the front (-Y) towards +X
def tn(a):a=radians(a);return V((cos(a),sin(a),0))      # tangent, viewer's right seen from outside
def P(a,r,z):return rd(a)*r+Z*z
def start():
 global vs,fs,uvs,sm,mi
 vs=[];fs=[];uvs=[];sm=[];mi=[]
def mark():return len(vs)
def spin(k,ang,c=O,ax='Z'):
 M=Matrix.Rotation(radians(ang),4,ax)
 for i in range(k,len(vs)):vs[i]=M@(vs[i]-c)+c
def face(ids,m,uv=None,smooth=True):
 # drop collapsed corners so nothing degenerate reaches the engine
 keep=[i for i in range(len(ids)) if (vs[ids[i]]-vs[ids[i-1]]).length>1e-4]
 if len(keep)<3:return
 if len(keep)<len(ids):uv=[uv[i] for i in keep] if uv else None;ids=[ids[i] for i in keep]
 fs.append(ids);sm.append(smooth);mi.append(slot(m))
 n=len(ids)
 if uv is None:uv=[(.5+.46*cos(tau*i/n),.5+.46*sin(tau*i/n)) for i in range(n)]
 if m<32:k=m%16;uvs.extend([((k%4+.009+.982*u)/4,(3-k//4+.009+.982*v)/4) for u,v in uv])
 elif m<36:k=m-32;uvs.extend([((k%2+.006+.988*u)/2,(1-k//2+.006+.988*v)/2) for u,v in uv])
 else:uvs.extend(uv)
TRI={}
def finish(name,origin=O,parent=None,auto=50):
 me=bpy.data.meshes.new(name);origin=V(origin);me.from_pydata([p-origin for p in vs],[],fs)
 used=sorted(set(mi))
 for k in used:me.materials.append(MATS[k])
 me.polygons.foreach_set('material_index',[used.index(k) for k in mi]);me.polygons.foreach_set('use_smooth',sm)
 uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',[c for p in uvs for c in p]);me.update();me.set_sharp_from_angle(angle=radians(auto))
 o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);place(o,origin,parent)
 me.calc_loop_triangles();TRI[name]=len(me.loop_triangles);return o
def place(o,origin,parent=None):
 if parent:o.parent=parent;o.location=V(origin)-parent.matrix_world.translation
 else:o.location=origin
 bpy.context.view_layer.update()
def join(rows,m,n,smooth=True,cap=True,closed=False,colors=None,flip=False,open_=False,uvr=1):
 base=len(vs);k=len(rows);vs.extend(sum(rows,[]));ll=k if closed else k-1;nn=n-1 if open_ else n
 for j in range(ll):
  for i in range(nn):
   a=base+j*n;b=base+((j+1)%k)*n;q=(i+1)%n;c=colors(i,j) if colors else m
   ids=[a+i,a+q,b+q,b+i];u0=(i*uvr/nn)%1;u1=u0+uvr/nn
   t=[(u0,j/ll),(u1,j/ll),(u1,(j+1)/ll),(u0,(j+1)/ll)]
   if flip:ids=ids[::-1];t=t[::-1]
   face(ids,c,t,smooth)
 if cap and not closed and not open_:
  face(list(range(base,base+n))[::-1],m,smooth=False);face(list(range(base+(k-1)*n,base+k*n)),m,smooth=False)
def lat(p,d,pr,m,n=24,cap=True,colors=None,phase=0):
 u,v,w=frame(d);p=V(p);ring=[u*cos(tau*i/n+phase)+v*sin(tau*i/n+phase) for i in range(n)]
 join([[p+w*h+r*e for e in ring] for h,r in pr],m,n,n>7,cap,False,colors)
def rod(a,b,r,m,n=12,be=0,r2=None):
 a,b=V(a),V(b);l=(b-a).length;rr=r if r2==None else r2
 lat(a,b-a,[(0,r),(l,rr)] if not be else [(0,r-be),(be,r),(l-be,rr),(l,rr-be)],m,n)
def bolt(p,d,r=.12,m=steel):
 p=V(p);d=V(d).normalized();u,v,w=frame(d);b=len(vs)
 for h in(-.02,r*.7):vs.extend([p+d*h+r*(u*cos(tau*i/6)+v*sin(tau*i/6)) for i in range(6)])
 for i in range(6):q=(i+1)%6;face([b+i,b+q,b+6+q,b+6+i],m,None,False)
 face(list(range(b+6,b+12)),m,None,False)
def sweep(pts,rad,m,n=10,closed=False,colors=None,cap=True,squash=1,uvr=1):
 pts=list(map(V,pts));rows=[]
 if not hasattr(rad,'__len__'):rad=[rad]*len(pts)
 for i,p in enumerate(pts):
  w=(pts[(i+1)%len(pts)]-pts[i-1]).normalized() if closed or (i and i<len(pts)-1) else (pts[1]-pts[0] if not i else pts[-1]-pts[-2]).normalized()
  if not i:u,v,w=frame(w)
  else:v=w.cross(u).normalized();u=v.cross(w)
  rows.append([p+rad[i]*(u*cos(tau*j/n)+squash*v*sin(tau*j/n)) for j in range(n)])
 join(rows,m,n,True,cap and not closed,closed,colors)
pipe=sweep
def ring(p,d,R,r,m,n=24,k=8,cols=None):
 lat(p,d,[(r*sin(tau*i/k),R+r*cos(tau*i/k)) for i in range(k+1)],m,n,False,cols)
def slab(p,u,v,w,poly,h,m,be=0,smth=False,mface=None):
 p=V(p);pts=[V((a,b)) for a,b in poly];rows=[]
 for z,e in ([(-h/2,be),(-h/2+be,0),(h/2-be,0),(h/2,be)] if be else [(-h/2,0),(h/2,0)]):
  row=[]
  for i,a in enumerate(pts):
   t=(a-pts[i-1]).normalized();r=(pts[(i+1)%len(pts)]-a).normalized();q=t+r;x,y=a+e*V((-q.y,q.x))/max(.25,1+t.dot(r));row.append(p+u*x+v*y+w*z)
  rows.append(row)
 join(rows,m,len(poly),smth)
def rect(a,b,r,k=2):
 a/=2;b/=2
 if not r:return [(-a,-b),(a,-b),(a,b),(-a,b)]
 return [(i*(a-r)+r*cos(t0+pi/2*q/k),j*(b-r)+r*sin(t0+pi/2*q/k)) for i,j,t0 in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,pi*1.5)] for q in range(k+1)]
def box(p,sz,m,b=0,ax=(X,Y,Z),radius=0):
 a,c,h=sz
 poly=rect(a,c,radius) if radius else rect(a,c,0) if not b else [(-a/2+b,-c/2),(a/2-b,-c/2),(a/2,-c/2+b),(a/2,c/2-b),(a/2-b,c/2),(-a/2+b,c/2),(-a/2,c/2-b),(-a/2,-c/2+b)]
 slab(p,*ax,poly,h,m,b,radius>0)
def beam(a,b,sz,m,be=0):a,b=V(a),V(b);box((a+b)*.5,(*sz,(a-b).length),m,be,frame(b-a))
def sticker(p,d,w,h,m,disc=False,n=32,rot=0):
 u,v,d=frame(d);p=V(p)
 if abs(d.z)<.94:u=Z.cross(d).normalized();v=d.cross(u)
 if rot:c,s=cos(radians(rot)),sin(radians(rot));u,v=u*c+v*s,v*c-u*s
 poly=[(.5*cos(tau*i/n),.5*sin(tau*i/n)) for i in range(n)] if disc else rect(1,1,0)
 i=len(vs);vs.extend([p+u*w*x+v*h*y for x,y in poly]);face(list(range(i,len(vs))),m,[(x+.5,y+.5) for x,y in poly],False)
def tiles(p,d,w,h,m,nw,nh,z=0):
 u=Z.cross(V(d)).normalized();v=V(d).cross(u)
 for i in range(nw):
  for j in range(nh):sticker(V(p)+u*w*((i+.5)/nw-.5)+v*h*((j+.5)/nh-.5),d,w/nw,h/nh,m(i,j) if callable(m) else m)
def ball(p,r,m,n=12,k=7,ax=(X,Y,Z)):
 u,v,w=ax;a,b,h=r if type(r)==tuple else (r,r,r)
 join([[V(p)+h*w*sin(t)+(a*u*cos(i*tau/n)+b*v*sin(i*tau/n))*cos(t) for i in range(n)] for t in [pi*(j/k-.5)*.99 for j in range(k+1)]],m,n)
def pins(p,d,R,count,r,m=steel):
 u,v,w=frame(d)
 for i in range(count):t=tau*(i+.5)/count;bolt(V(p)+R*(u*cos(t)+v*sin(t)),w,r,m)
def level(z,r,h,m,be=.06,n=64):
 # panelled ring so the paint does not stretch
 k=8
 def band(prof,cap=False):lat(O,Z,prof,m,n,False)
 pr=[(z-h/2,r-be),(z-h/2+be,r),(z+h/2-be,r),(z+h/2,r-be)]
 arcs([(q,p) for p,q in pr],0,360,n,m,8)
def arcs(prof,a0,a1,n,m,panels=1,smooth=True,flip=False,colors=None):
 # curved wall from (r,z) profile between two angles; UV restarts on every panel
 rows=len(prof);base=len(vs)
 for i in range(n+1):
  a=a0+(a1-a0)*i/n
  for r,z in prof:vs.append(P(a,r,z))
 L=[0]
 for q,w in zip(prof,prof[1:]):L.append(L[-1]+hypot(q[0]-w[0],q[1]-w[1])+1e-6)
 per=n/panels
 for i in range(n):
  u0=(i%per)/per;u1=u0+1/per
  for j in range(rows-1):
   A=base+i*rows+j;B=A+rows;ids=[A,B,B+1,A+1];t=[(u0,L[j]/L[-1]),(u1,L[j]/L[-1]),(u1,L[j+1]/L[-1]),(u0,L[j+1]/L[-1])]
   if flip:ids=ids[::-1];t=t[::-1]
   face(ids,colors(i,j) if colors else m,t,smooth)
def wheel(p,d,R,m=red):
 u,v,w=frame(d);p=V(p);ring(p,d,R,R*.12,m,20,6)
 for j in range(5):a=tau*j/5;rod(p-w*.065,p+R*(u*cos(a)+v*sin(a)),R*.085,m,6)
 rod(p-w*.146,p+w*.12,R*.25,m,10);bolt(p+w*.1,d,R*.16,gold)
def catmull(pts,k):
 out=[]
 for i in range(len(pts)-1):
  a,b,c,d=[V(pts[max(0,min(len(pts)-1,j))]) for j in(i-1,i,i+1,i+2)]
  for q in range(k):t=q/k;out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
 return out+[V(pts[-1])]
def arch(hw,top,r,k=6):
 pts=[(-hw,0),(-hw,(top-r)/2)]+[(-hw+r-r*cos(pi/2*i/k),top-r+r*sin(pi/2*i/k)) for i in range(k+1)]
 return pts+[(-x,z) for x,z in pts[::-1]]

G_=(1+sqrt(5))/2;IV=[V(p).normalized() for p in[(-1,G_,0),(1,G_,0),(-1,-G_,0),(1,-G_,0),(0,-1,G_),(0,1,G_),(0,-1,-G_),(0,1,-G_),(G_,0,-1),(G_,0,1),(-G_,0,-1),(-G_,0,1)]]
IF=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
def blob(p,r,m):
 # 20 triangle droplet, smooth shaded, creases off so it still reads round
 a,b,c=r if type(r)==tuple else (r,)*3;k=len(vs);p=V(p);vs.extend([p+V((q.x*a,q.y*b,q.z*c))*1.06 for q in IV])
 for f in IF:face([k+i for i in f],m,[(.2,.2),(.5,.8),(.8,.2)],True)
