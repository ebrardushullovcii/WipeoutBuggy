# Mesh kit. Same primitives as the water cannon (lathe, pipe, slab, ball...), extended with glow/glass slots, tapers and bolts.
import bpy,os,sys,random
from mathutils import Vector as V,Matrix
from math import *
SRC=os.path.dirname(os.path.abspath(__file__));D=os.path.dirname(SRC)
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));F=-Y;O=V((0,0,0))
NAMES='aqua yellow red ivory blue rub steel gold wood rope violet water copper orange cloud spark arc glow badge sign dial danger carsign cell plum'.split()
T={n:i for i,n in enumerate(NAMES)}
globals().update(T)
GLOW={spark,arc,glow};GRID=5
glass=100   # pseudo colour: tint tile + glass slot
class G:vs=[];fs=[];uvs=[];sm=[];mi=[];flip=False
def materials():
 img=[]
 for f in('Enamel','ORM'):
  i=bpy.data.images.load(os.path.join(SRC,'Livewire_'+f+'.png'));i.pack();img.append(i)
 img[1].colorspace_settings.name='Non-Color'
 out=[]
 for name in('M_Livewire_Enamel','M_Livewire_Glow','M_Livewire_Glass'):
  m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links.new;b=n['Principled BSDF'];o=n['Material Output']
  if 'Glass' in name:
   b.inputs[0].default_value=(.80,.74,1,1);b.inputs['Roughness'].default_value=.06;b.inputs['Alpha'].default_value=.17
   b.inputs['Coat Weight'].default_value=.6
   m.surface_render_method='BLENDED'
  else:
   t=n.new('ShaderNodeTexImage');t.image=img[0];t.location=(-810,260);l(t.outputs[0],b.inputs[0])
   if 'Glow' in name:
    b.inputs['Roughness'].default_value=.4;l(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.15
    m.use_backface_culling=True   # the violet outline of each bolt is an inverted hull
    mx=n.new('ShaderNodeMixShader');tr=n.new('ShaderNodeBsdfTransparent');ge=n.new('ShaderNodeNewGeometry')
    l(ge.outputs['Backfacing'],mx.inputs[0]);l(b.outputs[0],mx.inputs[1]);l(tr.outputs[0],mx.inputs[2]);l(mx.outputs[0],o.inputs[0])
   else:
    t=n.new('ShaderNodeTexImage');t.image=img[1];t.location=(-810,-140);s=n.new('ShaderNodeSeparateColor');s.location=(-400,-120)
    l(t.outputs[0],s.inputs[0]);l(s.outputs[1],b.inputs['Roughness']);l(s.outputs[2],b.inputs['Metallic'])
  out.append(m)
 return out
def polar(a):return X*cos(a)+Y*sin(a)
def frame(d):
 w=V(d).normalized();u=(Y if abs(w.x)>.93 else X);v=w.cross(u).normalized();return v.cross(w),v,w
def start():G.vs=[];G.fs=[];G.uvs=[];G.sm=[];G.mi=[];G.flip=False
def face(ids,m,uv=None,smooth=True):
 if uv is None:uv=[(.5+.46*cos(tau*i/len(ids)),.5+.46*sin(tau*i/len(ids))) for i in range(len(ids))]
 slot=0
 if m>=glass:m-=glass;slot=2
 elif m in GLOW:slot=1
 if G.flip:ids=ids[::-1];uv=uv[::-1]
 G.fs.append(ids);G.sm.append(smooth);G.mi.append(slot)
 G.uvs.extend([((m%GRID+.012+.976*u)/GRID,(GRID-1-m//GRID+.012+.976*v)/GRID) for u,v in uv])
def finish(name,origin,parent=None,mats=None,angle=50):
 me=bpy.data.meshes.new(name);me.from_pydata([p-origin for p in G.vs],[],G.fs)
 used=sorted(set(G.mi))
 for k in used:me.materials.append(mats[k])
 me.polygons.foreach_set('use_smooth',G.sm);me.polygons.foreach_set('material_index',[used.index(k) for k in G.mi])
 uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',[c for p in G.uvs for c in p]);me.update();me.set_sharp_from_angle(angle=radians(angle))
 o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
 if parent:o.parent=parent;o.location=origin-parent.matrix_world.translation
 else:o.location=origin
 bpy.context.view_layer.update();return o
def tw(x):x%=2;return x if x<=1 else 2-x
def join(rows,m,n,smooth=True,cap=True,closed=False,colors=None,wrap=True,rep=1):
 vs=G.vs;base=len(vs);k=len(rows);vs.extend(sum(rows,[]));ll=k if closed else k-1;nn=n if wrap else n-1
 for j in range(ll):
  for i in range(nn):
   a=base+j*n;b=base+((j+1)%k)*n;q=(i+1)%n
   c=colors(i,j) if colors else m
   e=1e-6;u0,u1=(tw(i/nn*rep+e),tw((i+1)/nn*rep-e)) if rep>1 else (i/nn,(i+1)/nn)
   face([a+i,a+q,b+q,b+i],c,[(u0,j/ll),(u1,j/ll),(u1,(j+1)/ll),(u0,(j+1)/ll)],smooth)
 if cap and not closed:
  face(list(range(base,base+n))[::-1],m,smooth=False);face(list(range(base+(k-1)*n,base+k*n)),m,smooth=False)
def lat(p,d,pr,m,n=24,cap=True,colors=None,phase=0,rep=1):
 u,v,w=frame(d);p=V(p);ring=[u*cos(tau*i/n+phase)+v*sin(tau*i/n+phase) for i in range(n)]
 join([[p+w*h+r*e for e in ring] for h,r in pr],m,n,n>7,cap,False,colors,True,rep)
def rod(a,b,r,m,n=12,be=0,r2=None):
 a,b=V(a),V(b);l=(b-a).length;rr=r if r2 is None else r2
 lat(a,b-a,[(0,r),(l,rr)] if not be else [(0,r-be),(be,r),(l-be,rr),(l,rr-be)],m,n)
def bolt(p,d,r=.08,m=steel):p=V(p);d=V(d);rod(p-d*.014,p+d*r*.73,r,m,6)
def pipe(pts,r,m,n=10,closed=False,colors=None):
 pts=list(map(V,pts));rows=[]
 for i,p in enumerate(pts):
  w=(pts[(i+1)%len(pts)]-pts[i-1]).normalized() if closed or (i and i<len(pts)-1) else (pts[1]-pts[0] if not i else pts[-1]-pts[-2]).normalized()
  if not i:u,v,w=frame(w)
  else:v=w.cross(u).normalized();u=v.cross(w)
  q=r[i] if type(r) in(list,tuple) else r
  rows.append([p+q*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n)])
 join(rows,m,n,True,not closed,closed,colors)
def ring(p,d,R,r,m,n=24,k=8,cols=None):
 lat(p,d,[(r*sin(tau*i/k),R+r*cos(tau*i/k)) for i in range(k+1)],m,n,False,cols)
def curve(a,b,c,d,k=8):return [V(a)*(1-t)**3+V(b)*(3*(1-t)**2*t)+V(c)*(3*t*t*(1-t))+V(d)*t**3 for t in [j/k for j in range(k+1)]]
def slab(p,u,v,w,poly,h,m,be=0,smth=False,side=None):
 p=V(p);pts=[V((a,b)) for a,b in poly];rows=[]
 for z,e in([(-h/2,be),(-h/2+be,0),(h/2-be,0),(h/2,be)] if be else [(-h/2,0),(h/2,0)]):
  row=[]
  for i,a in enumerate(pts):
   t=(a-pts[i-1]).normalized();r=(pts[(i+1)%len(pts)]-a).normalized();q=t+r
   x,y=a+e*V((-q.y,q.x))/max(.25,1+t.dot(r));row.append(p+u*x+v*y+w*z)
  rows.append(row)
 join(rows,m,len(poly),smth,colors=side and (lambda i,j:side))
def rect(a,b,r,k=2):
 a/=2;b/=2
 if not r:return [(-a,-b),(a,-b),(a,b),(-a,b)]
 return [(i*(a-r)+r*cos(t),j*(b-r)+r*sin(t)) for i,j,t0 in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,pi*1.5)] for t in [t0+pi/2*q/k for q in range(k+1)]]
def box(p,sz,m,b=0,ax=(X,Y,Z),radius=0):
 a,c,h=sz
 poly=rect(a,c,radius) if radius or not b else [(-a/2+b,-c/2),(a/2-b,-c/2),(a/2,-c/2+b),(a/2,c/2-b),(a/2-b,c/2),(-a/2+b,c/2),(-a/2,c/2-b),(-a/2,-c/2+b)]
 slab(p,*ax,poly,h,m,b,radius>0)
def beam(a,b,sz,m,be=0):a,b=V(a),V(b);box((a+b)*.5,(*sz,(a-b).length),m,be,frame(b-a))
def sticker(p,d,w,h,m,disc=False):
 u,v,d=frame(d);p=V(p)
 if abs(d.z)<.94:u=Z.cross(d).normalized();v=d.cross(u)
 poly=[(.5*cos(tau*i/32),.5*sin(tau*i/32)) for i in range(32)] if disc else rect(1,1,.09,3)
 i=len(G.vs);G.vs.extend([p+u*w*x+v*h*y for x,y in poly]);face(list(range(i,len(G.vs))),m,[(x+.5,y+.5) for x,y in poly],False)
def ball(p,r,m,n=12,k=7,ax=(X,Y,Z),rep=1):
 u,v,w=ax;a,b,h=r if type(r)==tuple else (r,r,r)
 join([[V(p)+h*w*sin(t)+(a*u*cos(i*tau/n)+b*v*sin(i*tau/n))*cos(t) for i in range(n)] for t in [pi*(j/k-.5)*.996 for j in range(k+1)]],m,n,rep=rep)
def pins(p,d,R,count,r,m=steel):
 u,v,w=frame(d)
 for i in range(count):t=tau*(i+.5)/count;bolt(V(p)+R*(u*cos(t)+v*sin(t)),w,r,m)
def level(z,r,h,m,be=.045,n=32,c=O):rod(c+Z*(z-h/2),c+Z*(z+h/2),r,m,n,be)
def zap(a,b,r,k=6,jag=.35,rng=random,hull=2.1,n=5,core=spark,skin=arc):
 'cartoon bolt: white hot core with a violet inverted-hull outline; pointed at b'
 a,b=V(a),V(b);u,v,w=frame(b-a);L=(b-a).length;pts=[a];s=1;ph=rng.uniform(0,tau)
 e=u*cos(ph)+v*sin(ph);g=w.cross(e)
 for i in range(1,k):
  t=(i+rng.uniform(-.22,.22))/k
  pts.append(a+w*L*t+e*s*jag*rng.uniform(.6,1.15)+g*jag*rng.uniform(-.35,.35));s=-s
 pts.append(b)
 path(pts,r,hull,n,core,skin)
def path(pts,r,hull=2.1,n=5,core=spark,skin=arc,taper=.75,close=False):
 k=len(pts)-1;rr=[r*(1-taper*(i/k)**1.5) for i in range(k+1)] if not close else r
 pipe(pts,rr,core,n,close)
 G.flip=True;pipe(pts,[q*hull+.012 for q in rr] if not close else r*hull,skin,n,close);G.flip=False
def puffs(L,m=cloud,n=14,k=9):
 'one cloud from overlapping spheres; the painted ramp runs over the whole cloud height'
 z0=min(p[2]-r*.86 for p,r in L);z1=max(p[2]+r*.86 for p,r in L)
 for p,r in L:
  p=V(p);base=len(G.vs)
  for j in range(k+1):
   t=pi*(j/k-.5)*.99
   for i in range(n):a=i*tau/n+j*.2;G.vs.append(p+V((r*cos(a)*cos(t),r*sin(a)*cos(t),r*.86*sin(t))))
  f=lambda q:min(.97,max(.03,(G.vs[q].z-z0)/(z1-z0)))
  for j in range(k):
   for i in range(n):
    q=[base+j*n+i,base+j*n+(i+1)%n,base+j*n+n+(i+1)%n,base+j*n+n+i]
    face(q,m,[(i/n,f(q[0])),((i+1)/n,f(q[1])),((i+1)/n,f(q[2])),(i/n,f(q[3]))])
BOLT=[(.18,-.98),(-.56,.13),(-.08,.13),(-.3,.98),(.6,-.22),(.1,-.22),(.52,-.98)]
def boltpoly(sx,sy):return [(a*sx,-b*sy) for a,b in BOLT]   # clockwise in image space -> CCW after flipping y
def star(R,r,k=5):return [((R if i%2==0 else r)*sin(-pi*i/k),(R if i%2==0 else r)*cos(pi*i/k)) for i in range(2*k)]
