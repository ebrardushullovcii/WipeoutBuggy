"""How flat things lie on the real ground of all three maps. lies(inner, outer, floor, skirt, ok):
puts a disc on 4,000 random places where surfers can walk and looks how often the ground shows through its floor or drops away under its edge.
It follows the rule in the README: tilt it with the ground, measured 1.8 m to each side, then lift it over the highest of 8 more points, by 0.3 m at most."""
import gzip,os,struct
import numpy as np
DATA=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../data')
def lies(inner,outer,floor,skirt,ok):
 for f in sorted(os.listdir(DATA)):
  if not f.startswith('ground-'):continue
  b=gzip.open(os.path.join(DATA,f)).read();_,w,h,cell,x0,y0,_=struct.unpack('<7i',b[4:32]);n=w*h;H=np.frombuffer(b,'<i2',n,32).reshape(h,w)/100.;O=np.frombuffer(b,'u1',n,32+2*n).reshape(h,w)==0;q=np.random.default_rng(1);y,x=np.nonzero(O[8:-8,8:-8]);i=q.choice(len(y),4000);X,Y=x[i]+8+q.random(4000)-.5,y[i]+8+q.random(4000)-.5
  def at(u,v):a,c=np.floor(u).astype(int),np.floor(v).astype(int);s,t=u-a,v-c;return (H[c,a]*(1-s)+H[c,a+1]*s)*(1-t)+(H[c+1,a]*(1-s)+H[c+1,a+1]*s)*t
  e=1.8;gx,gy=(at(X+e,Y)-at(X-e,Y))/(2*e),(at(X,Y+e)-at(X,Y-e))/(2*e);z=(at(X+e,Y)+at(X-e,Y)+at(X,Y+e)+at(X,Y-e))/4;up=np.zeros(4000);dn=np.zeros(4000)
  off=lambda r,a:at(X+r*np.cos(a),Y+r*np.sin(a))-z-gx*r*np.cos(a)-gy*r*np.sin(a);lift=np.clip(np.max([at(X,Y)-z]+[off(inner*.8,a) for a in np.linspace(0,2*np.pi,8,endpoint=False)],0)-.05,0,.3)
  for r in np.linspace(.3,outer,7):
   for a in np.linspace(0,2*np.pi,16,endpoint=False):
    d=off(r,a)-lift
    if r<=inner:up=np.maximum(up,d)
    if r>outer*.9:dn=np.maximum(dn,-d)
  ok('%s: lies well'%f[7:-7],(up>floor).mean()<.05 and (dn>skirt).mean()<.05,'ground shows through the floor in %.1f%% of places, edge hangs free in %.1f%%'%((up>floor).mean()*100,(dn>skirt).mean()*100))
def follows(P,T,floor,ok,n=500):
 """The better way: every point is lifted by the height of the ground below it. P, T: points and triangles of the model. Looks at the parts between 0.04 m and `floor` and says how often the ground still shows through."""
 low=T[(P[T][:,:,2].max(1)<floor)&(P[T][:,:,2].min(1)>.04)];W=np.array([(1,1,1),(2,2,0),(0,2,2),(2,0,2),(4,1,1),(1,4,1),(1,1,4)],float);W/=W.sum(1)[:,None]
 for f in sorted(os.listdir(DATA)):
  if not f.startswith('ground-'):continue
  b=gzip.open(os.path.join(DATA,f)).read();_,w,h,cell,x0,y0,_=struct.unpack('<7i',b[4:32]);c=w*h;H=np.frombuffer(b,'<i2',c,32).reshape(h,w)/100.;O=np.frombuffer(b,'u1',c,32+2*c).reshape(h,w)==0;q=np.random.default_rng(1);y,x=np.nonzero(O[8:-8,8:-8]);i=q.choice(len(y),n);bad=[]
  def at(u,v):a,c=np.floor(u).astype(int),np.floor(v).astype(int);s,t=u-a,v-c;return (H[c,a]*(1-s)+H[c,a+1]*s)*(1-t)+(H[c+1,a]*(1-s)+H[c+1,a+1]*s)*t
  for X,Y in zip(x[i]+8+q.random(n)-.5,y[i]+8+q.random(n)-.5):
   a=q.random()*6.283;R=np.array(((np.cos(a),np.sin(a)),(-np.sin(a),np.cos(a))));xy=P[:,:2]@R+(X,Y);z=P[:,2]+at(xy[:,0],xy[:,1]);p=np.einsum('wk,tkc->twc',W,np.c_[xy,z][low]);bad.append((at(p[...,0],p[...,1])-p[...,2]).max())
  bad=np.array(bad);ok('%s: follows the ground'%f[7:-7],(bad>0).mean()<.05,'ground shows through in %.1f%% of places'%((bad>0).mean()*100))
