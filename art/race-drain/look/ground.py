"""The ground: its paint, rocks on the steep banks, and grass, reeds and bushes. The shape of the ground is the plain race's and stays."""
from drain_kit import *
from scipy.ndimage import gaussian_filter
from skimage import measure
STRAW,GOLDEN,OLIVE,MOSS,EMERALD,BRACKEN='d6b04a','f0cf66','a9b04a','5fa457','2f8a5a','dd7a42'
ROCK,ROCK2,WETROCK,MUD,SAND_,SHELL='9aa7ab','c2c8bd','5d7480','7a6a4c','ecd29a','fbeecb'
GRANITE=['a7b0ad','8f9ca2','c3c5b6','7f8d95']
def noises(x,y):return cloud(x,y,55,11),cloud(x,y,21,12),cloud(x,y,8,13),cloud(x,y,3.4,14)
def paint(x,y,z,slope,hollow,shade):
 """Golden autumn meadows like at the dam, emerald where it stays wet, grey rock on the steep banks, sand and shells by the harbour."""
 A,B,C,D=noises(x,y);fine=.55*C+.45*D;e,S,h=beside(x,y);sea=ease(930,1090,x+26*A+12*B);wet=(S>R.FLOOD[0]-4)&(S<R.FLOOD[1]+6)
 c=paints(STRAW,(GOLDEN,.8*ease(0,1.2,-hollow+.4*A+.25*fine)),(OLIVE,.65*ease(.0,1.1,-A+.3*fine)),(MOSS,.9*ease(.1,.7,.8*shade+.55*hollow+.22*A+.12*C)),(EMERALD,.6*ease(.6,1.2,shade+.6*hollow+.15*fine)),(BRACKEN,.7*ease(1.0,1.7,.8*C+.7*B+.3*A)*ease(.5,.2,slope)))
 st=lambda q,k:np.copyto(c,c+np.clip(k,0,1)[...,None]*(rgb(q)-c))
 st(SAND_,sea*ease(26,9,z+2*B));st(SHELL,.7*sea*ease(.5,1.4,C+.5*B)*ease(20,7,z));st('c9b06a',.55*sea*ease(8,20,z+3*B))
 r=ease(.5,.78,slope+.10*C+.05*D);band=.5+.5*np.sin(z*2.3+1.6*C+.8*B);st(ROCK,r);r*=1-.9*sea;st(ROCK2,r*.8*ease(.55,.9,band));st(WETROCK,r*.6*ease(.35,.1,band));st(MOSS,.45*r*ease(.6,1.3,B+.4*C))                      # the harbour's walls are too steep for bands and moss, see quay.py
 bank=np.where(wet,ease(7.5,1.,e+1.6*C)*ease(3.2,.6,z-h+.4*C),0)*(1-sea*.4);st(MUD,.8*bank);st('4f9a6a',.6*bank*ease(.2,1.,B+.5*C));st('55706a',.9*np.where(wet,ease(1.2,.15,z-h+.25*C)*ease(9,4,e),0))
 dry=np.where(~wet&(S<R.L),1,0);st('c9a268',.85*dry*ease(5.5,1.5,e+1.1*C)*ease(3,1,abs(z-h)))
 X0,Y0,rad=R.DRAIN;q=np.hypot(x-X0,y-Y0);ins=ease(rad-14,rad-16,q);st('6f8c90',ins)
 st('3f7f8a',.9*ease(1.2,-.3,z+.3*B)*(x>880));st('f7efd6',.75*(x>880)*ease(.55,.1,abs(z-.75+.25*C)))
 return np.clip(c*(1+.045*fine)[...,None],0,1)
def ground_paint():
 """One colour for every point of the three ground meshes, in 256 steps."""
 had=set(bpy.data.materials);out={}
 with bpy.data.libraries.load(os.path.join(RACE,'race-drain.blend')) as (a,b):b.meshes=[n for n in a.meshes if n.startswith(('Headlands','Hinterland'))]
 names=list(b.meshes);q=np.load(os.path.join(RACE,'work/damground.npz'))
 from scipy.ndimage import map_coordinates
 def dam(x,y):
  X_,Y_=R.to_dam(x,y);i,j=(Y_-q['Y'][0]),(X_-q['X'][0]);inside=(i>=0)&(j>=0)&(i<len(q['Y'])-1)&(j<len(q['X'])-1);return np.stack([map_coordinates(q['C'][...,k].astype(float),[i,j],order=1,mode='nearest') for k in range(3)],-1).clip(0,1)**(1/2.2),inside
 for me in names:
  p=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',p);x,y,z=p.reshape(-1,3).T.astype(float);n=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('normal',n);n=n.reshape(-1,3);slope=np.hypot(n[:,0],n[:,1])/np.maximum(n[:,2],.05)
  if me.name.startswith('Headlands'):
   gx,gy,H=ground();g=gaussian_filter(H,5)-H;d=gx[1]-gx[0];hollow=np.clip(map_coordinates(g,[(y-gy[0])/d,(x-gx[0])/d],order=1,mode='nearest'),-2,2);shade=ease(-.05,.4,n[:,1]*.75-n[:,0]*.35);c=paint(x,y,z,slope,hollow,shade);D,inside=dam(x,y);w=ease(-8,-60,x+6*cloud(x,y,21,12))*inside;c=c+w[:,None]*(D-c)
  elif 'dam' in me.name:c,_=dam(x,y)
  else:
   A,B,C,_=noises(x*.4,y*.4);far=ease(1150,700,x);c=paints(SAND_,(STRAW,far),(OLIVE,far*ease(0,1,-A)),(MOSS,far*ease(.1,1,B)),(ROCK,.5*ease(60,100,z+9*A)));c+=(.35*ease(500,1500,np.hypot(x-600,y)))[:,None]*(rgb('b9cfd4')-c)
   c+=ease(2,-3,z)[:,None]*(rgb('3f8f9a')-c)
  out[me.name]=(np.clip(c,0,1)*255+.5).astype('u1');bpy.data.meshes.remove(me)
 for m in set(bpy.data.materials)-had:bpy.data.materials.remove(m)
 np.savez_compressed(os.path.join(HERE,'ground-paint.npz'),**out);print('ground paint',{k:len(v) for k,v in out.items()})
ground_paint()
# ---- Rocks. Nothing of it stands nearer than a few metres to a road
def off(x,y,h,gap):
 """Is this spot clear of every road, above and below?"""
 e,S,H=beside(x,y);return (e>gap)
_rocks=[]
def rocks():
 if _rocks:return _rocks
 gx,gy,H=ground();d=float(gx[1]-gx[0]);S=gaussian_filter(H,1.1);gv,gu=np.gradient(S,d);r=Random(31);z=float(3.)
 from scipy.ndimage import map_coordinates
 look=lambda A,Q:map_coordinates(A,[(Q[:,1]-gy[0])/d,(Q[:,0]-gx[0])/d],order=1,mode='nearest')
 while z<H.max():
  z+=r.uniform(1.6,3.1);th=r.uniform(.7,1.35)
  for path in measure.find_contours(S,z):
   A=np.c_[gx[0]+path[:,1]*d,gy[0]+path[:,0]*d];s=np.r_[0,np.cumsum(np.hypot(*np.diff(A,axis=0).T))]
   if s[-1]<5:continue
   t=np.arange(0,s[-1],1.35);Q=np.c_[np.interp(t,s,A[:,0]),np.interp(t,s,A[:,1])];g0,g1=look(gu,Q),look(gv,Q);k=np.hypot(g0,g1)+1e-9;out=-np.c_[g0,g1]/k[:,None];e,st,h=beside(*Q.T);e2,*_=beside(*(Q+out*3).T);ok=(k>.44)&(k<2.2)&(e>4.5)&(e2>3.2)&(e<75)&(st>30)
   ok&=np.hypot(Q[:,0]-R.DRAIN[0],Q[:,1]-R.DRAIN[1])>R.DRAIN[2]+18
   i=0
   while i<len(Q)-3:
    if not ok[i]:i+=1;continue
    n=r.randint(3,8)
    if r.random()>.6:i+=n+r.randint(0,4);continue
    j=i
    while j<len(Q)-1 and j-i<n and ok[j+1]:j+=1
    if j-i<2:i=j+1;continue
    _rocks.append((float(st[i]),z,th,Q[i:j+1].copy(),out[i:j+1].copy(),k[i:j+1].copy(),r.random()));i=j+1+r.randint(0,2)
 print(len(_rocks),'ledges');return _rocks
ROCKS=6
def stone(b,x,y,s,seed,cols=None,h=None):
 r=Random(seed);h=float(ht(x,y)) if h is None else h;n=seg(8,5);a0=r.uniform(0,6);P=[];c=cols or r.choice([(GRANITE[1],GRANITE[0],GRANITE[2],'d9d8c6'),(GRANITE[3],GRANITE[1],GRANITE[0],'b4bd9a')])
 for z,w in ((-.5,1.),(.1,1.08),(.55,.92),(.82,.55)):
  for i in range(n):a=a0+tau*i/n;q=s*w*(1+.16*sin(3*a+x)+r.uniform(-.06,.06));P.append(V((x+q*1.25*cos(a),y+q*sin(a),h+s*z*.95)))
 b.add(P,[[k*n+i,k*n+(i+1)%n,k*n+n+(i+1)%n,k*n+n+i] for k in range(3) for i in range(n)]+[[3*n+i for i in range(n)]],[k for k in c[:3] for _ in range(n)]+[c[3]],False,None,.07,(x,y,h))
def slope(k):
 def f():
  b=Batch(200+k)
  for st,z,th,Q,O,G,rnd in [q for q in rocks() if int(min(max(q[0],0)//(1500/ROCKS),ROCKS-1))==k]:
   r=Random(int(rnd*1e6));tone=mix(r.choice(GRANITE),'8d9aa0',r.uniform(0,.3));hi,lo=mix(tone,'f2edd6',.42),mix(tone,'33505c',.42)
   if rnd<.45:hi=mix(hi,'8fae52',.6)
   V_=[];push=r.uniform(.4,1.05);n=len(Q)
   for j,(q,o,g) in enumerate(zip(Q,O,G)):
    end=j in (0,n-1);w=push*(.3 if end else 1.)+r.uniform(-.16,.16);run=th/max(g,.4);z1=z+th*(.62 if end else 1.)+r.uniform(-.09,.09);low=min(float(ht(*(q+o*(w+.2)))),z)-.45
    for a,h in ((-run-.9,z1-.06),(w-.36,z1),(w,z1-.28),(w-.12,low)):p=q+o*a;V_.append(V((p[0],p[1],h)))
   F=[[a*4+s,a*4+4+s,a*4+5+s,a*4+1+s] for a in range(n-1) for s in range(3)]+[[0,1,2,3],[4*n-4,4*n-3,4*n-2,4*n-1]];mid=sum(V_,V())/len(V_)-Z*.4;b.add(V_,F,[(hi,light(hi,.12),tone)[s] for a in range(n-1) for s in range(3)]+[mix(tone,lo,.35)]*2,False,None,.07,mid)
   if rnd<.7:
    for _ in range(r.randint(1,3)):
     j=r.randrange(n);p=Q[j]+O[j]*(push+r.uniform(.5,2.4))
     if off(p[0],p[1],0,4.):stone(b,p[0],p[1],r.uniform(.25,.7),r.randrange(9999),(tone,tone,hi,hi))
  return {'stone':b}
 return f
for k in range(ROCKS):piece('Slope rocks %d'%(k+1))(slope(k))
