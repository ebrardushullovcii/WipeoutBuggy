"""The sky over the race: autumn clouds that the wind has torn to pieces. They hang far outside the road and stand still. The colours of the sky itself are in Tools/races/DownTheDrain.json."""
from drain_kit import *
from skimage import measure
WIND=205.                                                              # where the wind blows to, in degrees: from the harbour back to the dam
TOP,SIDE,BELLY,DARK='ffeecb','f3b98c','98a3c8','6a78a6'
def torn(seed,puffs,rags,cell=2.7):
 """One cloud, about 300 m long, with the wind along +X. puffs: balls (x, y, z, radius) heaped on a flat belly at z=0. rags: shreds (x, y, z, length, thickness) that start in it and that the wind pulls out towards its back, thinner and thinner."""
 r=np.random.default_rng(seed);P_,Q=np.array(puffs,float),np.array(rags,float);lo=np.minimum((P_[:,:3]-P_[:,3:]).min(0),(Q[:,:3]-np.c_[Q[:,3],Q[:,4]*2+9,Q[:,4]*2]).min(0))-9;hi=np.maximum((P_[:,:3]+P_[:,3:]).max(0),(Q[:,:3]+np.c_[Q[:,4],Q[:,4]*2+9,Q[:,4]*2+.2*Q[:,3]]).max(0))+9
 X,Y,H=np.meshgrid(*[np.arange(a,b,cell) for a,b in zip(lo,hi)],indexing='ij');k=.5;f=np.zeros(X.shape)
 from scipy.ndimage import gaussian_filter,map_coordinates
 def noise(size,long):n=gaussian_filter(r.normal(size=(40,40,40)),1.5,mode='wrap');n/=n.std();return map_coordinates(n,[(X/long+H*.4)/size*3.%40,Y/size*3.%40,H/size*3.%40],order=1,mode='grid-wrap')
 for x,y,z,q in puffs:f+=np.exp(-k*(np.sqrt((X-x)**2+(Y-y)**2+(H-z)**2)-q))
 d=-np.log(f+1e-9)/k;d=np.maximum(d,-(H+3.+2.2*noise(40,2.)))                                                                      # the flat belly
 f=np.zeros(X.shape)
 for x,y,z,l,t in rags:u=np.clip((x-X)/l,0,1);w=t*(1-u)**.8*(1+.35*np.sin(u*9+x));f+=np.exp(-.35*(np.hypot(np.hypot(Y-y-9*np.sin(u*2.6+x),(H-z-.16*l*u*u-3*np.sin(u*7+y))*1.7),(np.abs(X-x+l/2)-l/2).clip(0))-w))
 d=np.minimum(d,-np.log(f+1e-9)/.35);d+=1.6*np.abs(noise(30,1.6))+1.1*noise(15,1.8)                                                  # and what the wind bites out of it
 d=gaussian_filter(d,.6);d[[0,-1]]=9;d[:,[0,-1]]=9;d[:,:,[0,-1]]=9
 P,F,_,_=measure.marching_cubes(d,0.);from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components
 e=np.vstack([F[:,:2],F[:,1:]]);_,g=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2));keep=np.bincount(g)[g]>60;F=F[keep[F[:,0]]];used,F=np.unique(F,return_inverse=True);P=P[used];F=F.reshape(-1,3)
 if np.einsum('ij,ij->',P[F[:,0]],np.cross(P[F[:,1]],P[F[:,2]]))<0:F=F[:,::-1]
 return P*cell+lo,F
def shape(k):
 """Heaps of puffs, highest in front, with a gap or two, and shreds behind."""
 r=Random(710+k);L=[];span,high,gaps=((250,46,(.48,)),(190,60,()),(290,34,(.3,.66)),(110,26,()))[k];x=-span/2
 while x<span/2:
  t=x/span+.5;s=(.35+.65*sin(pi*min(1,.12+t*1.02))**.7)*(1 if all(abs(t-g)>.055 for g in gaps) else .0);w=high*s
  if s:
   for y,z,q in [(0,.4,.5)]+[(r.uniform(-.7,.7),r.uniform(.2,.4),r.uniform(.26,.4)) for _ in range(3)]+[(r.uniform(-.25,.25),r.uniform(.62,.9),r.uniform(.2,.34)) for _ in range(2)]:
    c=V((x+r.uniform(-.25,.25)*high,y*high,z*w));q*=w;L.append((*c,q))
    for _ in range(3):n=V((r.gauss(0,1),r.gauss(0,1),abs(r.gauss(.3,.8)))).normalized();L.append((*(c+n*q*.82),q*r.uniform(.3,.5)))      # like a cauliflower
  x+=high*.42
 T=[]
 for i in range((13,12,14,8)[k]):                                      # at the back it frays out, low down furthest
  g=(i+r.random())/14;x=-span*(.5-.42*g*r.uniform(.6,1.4));T.append((x,r.uniform(-.8,.8)*high,high*r.uniform(.08,.35+.5*g),r.uniform(.42,.75)*(60+.45*span),r.uniform(.13,.24)*high+2.5))
 for _ in range(3):x=r.uniform(-.1,.4)*span;T.append((x,r.choice((-1,1))*high*.8,high*r.uniform(.1,.5),r.uniform(60,110),r.uniform(.12,.18)*high+2))
 T+=[(-span/2-r.uniform(60,130),r.uniform(-.8,.8)*high,r.uniform(.1,.9)*high,r.uniform(50,95),r.uniform(5,8)) for _ in range(5)]          # already torn off
 return L,T
def cloud_piece(k):
 def f():
  P,F=torn(40+k,*shape(k));me=bpy.data.meshes.new('raw');me.from_pydata(P.tolist(),[],F.tolist());me.validate();o=bpy.data.objects.new('raw',me);bpy.context.scene.collection.objects.link(o)
  m=o.modifiers.new('few','DECIMATE');m.ratio=min(1.,(5200,4600,5200,2400)[k]/len(F));dg=bpy.context.evaluated_depsgraph_get();q=o.evaluated_get(dg).to_mesh();p=np.empty(len(q.vertices)*3,'f');q.vertices.foreach_get('co',p);p=p.reshape(-1,3);t=np.array([list(a.vertices) for a in q.polygons if len(a.vertices)==3]);n=np.empty(len(p)*3,'f');q.vertices.foreach_get('normal',n);n=n.reshape(-1,3);bpy.data.objects.remove(o)
  h=(p[:,2]-p[:,2].min())/np.ptp(p[:,2]);up=.7*n[:,2]+.55*(h-.35)+.15*n[:,0];c=paints(BELLY,(DARK,.75*ease(-.35,-.75,up)),(SIDE,ease(-.2,.25,up)),(TOP,ease(.15,.6,up)))
  return sheet('Cloud',p,t,c,'cloud')
 return f
def over(x,y,r):
 """The highest hill below a cloud that reaches r metres in every direction."""
 if not _hills:
  had=set(bpy.data.materials)
  with bpy.data.libraries.load(os.path.join(RACE,'race-drain.blend')) as (a,b):b.meshes=[n for n in a.meshes if n.startswith(('Headlands','Hinterland'))]
  for me in list(b.meshes):q=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',q);_hills.append(q.reshape(-1,3));bpy.data.meshes.remove(me)
  for m in set(bpy.data.materials)-had:bpy.data.materials.remove(m)
 return max((float(q[k,2].max()) for q in _hills for k in [np.hypot(q[:,0]-x,q[:,1]-y)<r] if k.any()),default=0.)
_hills=[]
def hang():
 """Where they hang: round the whole race and never above the road, big ones far away. The game's camera looks down a little, so it only sees the lowest 8 degrees of the sky. That's where most of them are."""
 W=way()[0];mid=W.mean(0);F=[[] for _ in range(4)];r=Random(12);n=22
 for i in range(n):
  a=tau*(i+r.uniform(-.3,.3))/n;k=(0,1,3,2,1,0,3)[i%7];size=r.uniform(1.1,1.9)*(1. if i%3 else 1.5);gap=(620,1150,1700)[i%3]*r.uniform(.9,1.15);d=np.array([cos(a),sin(a)]);far=((W-mid)@d).max()+gap;p=mid+d*far;up=max(gap*(r.uniform(.045,.12) if i%5 else .24)+20,over(*p,230*size)+25)
  F[k].append(Matrix.Translation(V((float(p[0]),float(p[1]),up)))@rot('Z',WIND+r.uniform(-9,9))@Matrix.Scale(size,4))
 return F
for k,F in enumerate(hang()):
 if F:piece('Cloud %d'%(k+1),frames=F)(cloud_piece(k))
