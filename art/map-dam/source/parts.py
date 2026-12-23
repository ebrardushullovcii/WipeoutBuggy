"""Everything that stands on the ground, as plain points and faces, made from Redwater's pieces. No Blender needed, so the test car can drive it too.
python source/parts.py writes work/collision.npz, exactly the solid triangles of the map."""
import importlib.util,json,sys
from math import *
from pathlib import Path
import numpy as np
spec=importlib.util.spec_from_file_location('redwater',Path('../map-redwater/source/pieces.py'));rw=importlib.util.module_from_spec(spec);spec.loader.exec_module(rw)
Shape,matrix,triangles,box_at=rw.Shape,rw.matrix,rw.triangles,rw.box_at
orange,gold,navy,mint,teal,cream,red='ef8a3c','ffbc31','17314a','32d4be','138995','ffe6c0','d9503a'
def house(hue,band):
 """Redwater's 12 x 12 m house on longer legs: the streets lie deeper here."""
 v,f,c=rw.house(hue,band);v=v.copy();v[v[:,2]<-8.9,2]=-12.;return v,f,c
def deck(length,width):
 """Redwater's slab from hill to hill, in the colours of the dam."""
 v,f,c=rw.span(length,width,6.5,1.1,'d9d2c4');swap={rw.rust:'a39c90',rw.wood:'e4ddcf'};return v,f,[swap.get(k,k) for k in c]
def barge():
 """Stranded ferry, 48 x 28 m at the ground, deck 30 x 12 m and 4 m up. Every side is a ramp, the bow and stern kick a little."""
 s=Shape();top=[(-15,-6),(15,-6),(15,6),(-15,6)];low=[(-26,-16),(26,-16),(26,16),(-26,16)];up=lambda x:4.+.5*(abs(x)/15)**4
 xs=[-15,-11,-6,0,6,11,15]
 for a,b in zip(xs,xs[1:]):
  s.face([(a,-6,up(a)),(b,-6,up(b)),(b,6,up(b)),(a,6,up(a))],cream if int((a+15)//5)%2 else 'c98048')
  for k in (-1,1):
   q=[(a,k*6,up(a)),(b,k*6,up(b)),(b*26/15,k*16,-1.),(a*26/15,k*16,-1.)];s.face(q if k>0 else q[::-1],red)
 for k in (-1,1):
  q=[(k*15,-6,4.5),(k*15,6,4.5),(k*26,16,-1.),(k*26,-16,-1.)];s.face(q[::-1] if k>0 else q,teal)
 return s.data()
def gate_legs(plan):
 """Two steel posts per sluice gate, bolted to the lake side of the bridge deck above the passage, so no car on the ground meets them. They carry the raised gate. (x, y, turn in degrees)"""
 out=[]
 for x,y,g in plan['gates']:
  for k in (-1,1):t=radians(g);out.append((x+k*13*cos(t)-14.1*sin(t),y+k*13*sin(t)+14.1*cos(t),g))
 return out
def foot(x,y,z0,z1,r=1.):
 s=Shape();p=lambda i,z:(x+r*cos(tau*i/10),y+r*sin(tau*i/10),z)
 for i in range(10):s.face([p(i,z0),p(i+1,z0),p(i+1,z1),p(i,z1)],orange)
 return s.data()
def lay(plan):
 """Shapes by name, and where they stand: (name, x, y, z, turn, up or None)."""
 shapes={'Lake house 0':house('4f9fb5',orange),'Lake house 1':house('e9a45c',teal),'Lake house 2':house('f3d27a',red),'Buoy kicker':rw.cone(),'Stranded barge':barge(),'Roof wedge':rw.wedge(18),'Roof bridge':rw.plank(),'Dam bridge • deck':deck(plan['gate_size'][1],plan['gate_size'][0])};put=[]
 for x,y,z,k in plan['houses']:put.append(('Lake house %d'%k,x,y,z,0.,None))
 for x,y,z in plan['wedges']:put.append(('Roof wedge',x,y,z,0.,None))
 for x,y,z in plan['bridges']:put.append(('Roof bridge',x,y,z,0.,None))
 for key,n in (('cones','Buoy kicker'),('barges','Stranded barge')):
  for x,y,z,a,b in plan[key]:u=np.array([-a,-b,1.]);put.append((n,x,y,z,.3*x,tuple(u/np.linalg.norm(u))))
 for x,y,g in plan['gates']:put.append(('Dam bridge • deck',x,y,plan['gate_size'][2],radians(g-90),None))
 return shapes,put
def drum(x,y,z0,r,h,n=16):
 s=Shape();p=lambda i,z:(x+r*cos(tau*i/n),y+r*sin(tau*i/n),z)
 for i in range(n):s.face([p(i,z0),p(i+1,z0),p(i+1,z0+h),p(i,z0+h)],teal)
 s.face([p(i,z0+h) for i in range(n)],orange);s.face([p(-i,z0) for i in range(n)],teal);return s.data()
def solids(plan):
 """(name, points, faces, colours) in world space for everything a car can hit."""
 shapes,put=lay(plan);out=[]
 for n,x,y,z,t,up in put:v,f,c=shapes[n];out.append((n,v@matrix(t,up).T+[x,y,z],f,c))
 for n,x,y,w,d,t,h in plan['barriers']:v,f,c=box_at(x,y,w,d,t,21.4 if n.startswith('LOCK') else 0,h,gold if n.startswith('LOCK') else teal);out.append((n,v,f,c))
 for x,y,g in gate_legs(plan):out.append(('Gate leg',*foot(x,y,42.8,72)))
 v,f,c=box_at(0,0,21,28,0,35,37,navy);out.append(('Garage frame',v,f,c));out.append(('Tank base',*drum(0,0,37,11.8,18)));return out
if __name__=='__main__':
 plan=json.loads(Path('work/map.json').read_text());Z=np.load('work/map.npz')['z'];X0,X1,Y0,Y1=plan['extent'];T=[];I=[];names=[]
 for n,v,f,c in solids(plan):t=v[triangles(f)];T.append(t.astype('f4'));I.append(np.full(len(t),len(names),'i4'));names.append(n)
 np.savez('work/collision.npz',tri=np.vstack(T),id=np.concatenate(I),names=np.array(names),gx=np.arange(X0,X1+1.),gy=np.arange(Y0,Y1+1.),H=Z,water=-50.);print('solids',len(names),'triangles',sum(map(len,T)))
