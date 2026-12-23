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
def roofboat():
 """A fishing boat, bow up, sunk into a roof: its deck is a ramp 10 m long and 2.4 m high, heading +X. The sides slope, so a car climbs it from anywhere but the bow."""
 s=Shape();prof=[(-5.6,-.03),(-4.2,.12),(-2.6,.5),(-.8,1.02),(1.2,1.64),(3.2,2.22),(4.4,2.5),(5.,2.5)];w=lambda x:2.5 if x<2 else 2.5-.22*(x-2)
 for i,((a,p),(b,q)) in enumerate(zip(prof,prof[1:])):
  s.face([(a,-w(a),p),(b,-w(b),q),(b,w(b),q),(a,w(a),p)],'c98048' if i%2 else cream)
  for k in (-1,1):
   f=[(a,k*w(a),p),(b,k*w(b),q),(b,k*(w(b)+max(0,q)*1.05),-.03),(a,k*(w(a)+max(0,p)*1.05),-.03)];s.face(f if k>0 else f[::-1],red)
 a,p=prof[-1];s.face([(a,w(a),p),(a,-w(a),p),(a,-w(a)-p*1.05,-.03),(a,w(a)+p*1.05,-.03)][::-1],teal);return s.data()
def fountain():
 """Round fountain, 16 m across. Its steps are a ramp from every side, the basin is 0.5 m deep."""
 s=Shape();prof=[(8.6,-.5),(7.8,-.02),(6.8,.22),(5.8,.6),(5.,1.),(4.3,1.2),(3.8,1.15),(3.5,.7),(0.,.62)];n=32;p=lambda r,z,i:(r*cos(tau*i/n),r*sin(tau*i/n),z)
 for i in range(n):
  for j,((r,z),(q,h)) in enumerate(zip(prof,prof[1:])):
   if q:s.face([p(r,z,i),p(r,z,i+1),p(q,h,i+1),p(q,h,i)],cream if j%2 else teal)
   else:s.face([p(r,z,i),p(r,z,i+1),(0,0,h)],teal)
 return s.data()
def giant_plug():
 """The rubber plug of the Plughole, 11 m across. Drive over it from any side."""
 s=Shape();prof=[(6.2,-.5),(5.4,-.02),(4.6,.4),(3.9,.95),(3.4,1.4),(0,1.5)];n=28;p=lambda r,z,i:(r*cos(tau*i/n),r*sin(tau*i/n),z)
 for i in range(n):
  for (r,z),(q,h) in zip(prof,prof[1:]):s.face([p(r,z,i),p(r,z,i+1),p(q,h,i+1),p(q,h,i)] if q else [p(r,z,i),p(r,z,i+1),(0,0,h)],'ff4fa0')
 return s.data()
def lay(plan):
 """Shapes by name, and where they stand: (name, x, y, z, turn, up or None)."""
 shapes={'Lake house 0':house('4f9fb5',orange),'Lake house 1':house('e9a45c',teal),'Lake house 2':house('f3d27a',red),'Buoy kicker':rw.cone(),'Stranded barge':barge(),'Roof wedge':rw.wedge(18),'Roof bridge':rw.plank(),'Roof boat':roofboat(),'Town fountain':fountain(),'Giant plug':giant_plug(),'Dam bridge • deck':deck(plan['gate_size'][1],plan['gate_size'][0])};put=[]
 for x,y,z,k in plan['houses']:put.append(('Lake house %d'%k,x,y,z,0.,None))
 for x,y,z in plan['wedges']:put.append(('Roof wedge',x,y,z,0.,None))
 for x,y,z in plan['bridges']:put.append(('Roof bridge',x,y,z,0.,None))
 for key,n in (('cones','Buoy kicker'),('barges','Stranded barge')):
  for x,y,z,a,b in plan[key]:u=np.array([-a,-b,1.]);put.append((n,x,y,z,.3*x,tuple(u/np.linalg.norm(u))))
 x,y,z=plan['roofboat'];put.append(('Roof boat',x,y,z,0.,None));put.append(('Giant plug',*plan['bigplug'],0.,None));x,y=plan['square'];put.append(('Town fountain',x,y,plan['street'],0.,None))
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
 for n,x,y,w,d,t,h in plan['barriers']:v,f,c=box_at(x,y,w,d,t,31.4 if n.startswith('LOCK') else 0,h,gold if n.startswith('LOCK') else teal);out.append((n,v,f,c))
 for x,y,g in plan['gates'][1:2]:                                      # the guard house, on brackets beside gate 2
  t=radians(g);v=15.5;s_=16.6;out.append(('Guard house',*box_at(x+v*cos(t)+s_*sin(t),y+v*sin(t)-s_*cos(t),6.8,5.,g,43.8,48.5,cream)))
 shape=json.loads(Path('work/landmarks.json').read_text())             # from landmarks.py
 for n,x,y,z,t in plan['landmarks']:q=shape[n];out.append((q['name'],np.array(q['v'])@matrix(radians(t)).T+[x,y,z],[tuple(k) for k in q['f']],[teal]*len(q['v'])))
 for k,x,y,z,sc,_ in plan['trees']:v,f,c=foot(x,y,z-.4,z+4.*sc,.42*sc);out.append(('Tree trunk',v,f,c))
 for x,y,g in gate_legs(plan):out.append(('Gate leg',*foot(x,y,42.8,72)))
 v,f,c=box_at(0,0,21,28,0,35,37,navy);out.append(('Garage frame',v,f,c));out.append(('Tank base',*drum(0,0,37,11.8,18)));return out
if __name__=='__main__':
 plan=json.loads(Path('work/map.json').read_text());Z=np.load('work/map.npz')['z'];X0,X1,Y0,Y1=plan['extent'];T=[];I=[];names=[]
 for n,v,f,c in solids(plan):t=v[triangles(f)];T.append(t.astype('f4'));I.append(np.full(len(t),len(names),'i4'));names.append(n)
 np.savez('work/collision.npz',tri=np.vstack(T),id=np.concatenate(I),names=np.array(names),gx=np.arange(X0,X1+1.),gy=np.arange(Y0,Y1+1.),H=Z,water=-50.);print('solids',len(names),'triangles',sum(map(len,T)))
