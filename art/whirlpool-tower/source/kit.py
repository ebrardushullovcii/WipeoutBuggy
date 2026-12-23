# Mesh kit. The same primitives as the lightning tower (lathe, pipe, slab, ball...), on Gurgle's own paint sheet.
import bpy,os,sys,random
from mathutils import Vector as V,Matrix,Quaternion
from math import *
SRC=os.path.dirname(os.path.abspath(__file__));D=os.path.dirname(SRC)
if SRC not in sys.path:sys.path.insert(0,SRC)
from sheet import *
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));F=-Y;O=V((0,0,0))
TN={n:i for i,n in enumerate(NAMES)};globals().update({n:i for n,i in TN.items()})
RECT=[(x/SIZE,1-(y+h)/SIZE,w/SIZE,h/SIZE) for x,y,w,h in TILES.values()]
GLOW={glow};glass=100;shine=200   # pseudo colours: tint tile + glass or light beam slot
class G:vs=[];fs=[];uvs=[];sm=[];mi=[];flip=False
MATN=('M_Gurgle_Paint','M_Gurgle_Glow','M_Gurgle_Glass','M_Gurgle_Beam')
def materials():
 img=[]
 for f in('Paint','ORM'):i=bpy.data.images.load(os.path.join(SRC,'Gurgle_'+f+'.png'));i.pack();img.append(i)
 img[1].colorspace_settings.name='Non-Color';out=[]
 for name in MATN:
  m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links.new;b=n['Principled BSDF']
  t=n.new('ShaderNodeTexImage');t.image=img[0];t.location=(-810,260);l(t.outputs[0],b.inputs[0])
  if name.endswith('Paint'):
   t=n.new('ShaderNodeTexImage');t.image=img[1];t.location=(-810,-140);s=n.new('ShaderNodeSeparateColor');s.location=(-400,-120)
   l(t.outputs[0],s.inputs[0]);l(s.outputs[1],b.inputs['Roughness']);l(s.outputs[2],b.inputs['Metallic'])
  elif name.endswith('Glow'):b.inputs['Roughness'].default_value=.4;l(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.6
  elif name.endswith('Glass'):b.inputs['Roughness'].default_value=.08;b.inputs['Alpha'].default_value=.30;m.surface_render_method='BLENDED'
  else:l(t.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.;b.inputs['Alpha'].default_value=.10;m.surface_render_method='BLENDED'
  out.append(m)
 return out
def polar(a):return X*cos(a)+Y*sin(a)
def frame(d):
 w=V(d).normalized();u=(Y if abs(w.x)>.93 else X);v=w.cross(u).normalized();return v.cross(w),v,w
def start():G.vs=[];G.fs=[];G.uvs=[];G.sm=[];G.mi=[];G.flip=False
def face(ids,m,uv=None,smooth=True,raw=False):
 if uv is None:uv=[(.5+.46*cos(tau*i/len(ids)),.5+.46*sin(tau*i/len(ids))) for i in range(len(ids))]
 slot=0
 if m>=shine:m-=shine;slot=3
 elif m>=glass:m-=glass;slot=2
 elif m in GLOW:slot=1
 if G.flip:ids=ids[::-1];uv=uv[::-1]
 x,y,w,h=RECT[m];e=.0 if raw else .014
 G.fs.append(ids);G.sm.append(smooth);G.mi.append(slot);G.uvs.extend([(x+w*(e+(1-2*e)*u),y+h*(e+(1-2*e)*v)) for u,v in uv])
def finish(name,mats,angle=50):
 me=bpy.data.meshes.new(name);me.from_pydata(G.vs,[],G.fs);used=sorted(set(G.mi))
 for k in used:me.materials.append(mats[k])
 me.polygons.foreach_set('use_smooth',G.sm);me.polygons.foreach_set('material_index',[used.index(k) for k in G.mi])
 uv=me.uv_layers.new(name='UVMap');uv.data.foreach_set('uv',[c for p in G.uvs for c in p]);me.validate();me.update();me.set_sharp_from_angle(angle=radians(angle));return me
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

def star(R,r,k=5):return [((R if i%2==0 else r)*sin(-pi*i/k),(R if i%2==0 else r)*cos(pi*i/k)) for i in range(2*k)]
def turn(a,ax):return Matrix.Rotation(radians(a),4,ax)
def moved(i0,M):
 'transform everything made since vertex i0'
 for i in range(i0,len(G.vs)):G.vs[i]=M@G.vs[i]
def sheet_grid(f,nu,nv,m,uv=lambda u,v:(u,v),smooth=True,raw=False,flip=False):
 'a surface from f(u,v), u and v from 0 to 1. Faces look along dU x dV'
 b=len(G.vs);G.vs.extend([V(f(i/nu,j/nv)) for j in range(nv+1) for i in range(nu+1)])
 for j in range(nv):
  for i in range(nu):
   q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];q=q[::-1] if flip else q
   face([b+c*(nu+1)+a for a,c in q],m,[uv(a/nu,c/nv) for a,c in q],smooth,raw)
