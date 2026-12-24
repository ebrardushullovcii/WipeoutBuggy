"""Where the plants grow. Writes plants.npz, which place.py reads. The plants themselves are the dam's (../plants-dam).
Reeds stand along the water, bushes and ferns on the green banks, and grass in tufts where the cars come close. Nothing grows on a road or stops a car, except the trunks of the trees that were there before."""
from drain_kit import *
KINDS_=[f'{n}_0{i}' for n in ('Tuft','Reed','Bush','Fern','MapleGold','MapleRed','Birch') for i in range(3)];AT={k:i for i,k in enumerate(KINDS_)}
rng=np.random.default_rng(77);S=np.arange(-40,1500,1.);lx,ly,_=R.line(S);things=[]
for f in ('gates','river','harbour'):                                    # where something stands already
 with bpy.data.libraries.load(os.path.join(HERE,'work',f+'.blend')) as (a,b):b.objects=list(a.objects)
 for o in b.objects:
  if o.matrix_basis.translation.length>1:
   c=[o.matrix_basis@V(k) for k in o.bound_box];x,y=[k.x for k in c],[k.y for k in c]
   if max(x)-min(x)<40:things.append(((min(x)+max(x))/2,(min(y)+max(y))/2,hypot(max(x)-min(x),max(y)-min(y))/2*.75))
 for m in list(bpy.data.objects):bpy.data.objects.remove(m)
things=np.array(things)
def scatter(n,kind,near,far,size,seed,want,steep=.9):
 """n tries between `near` and `far` metres beside the roads. want(x, y, z, edge, station): how likely something grows there, 0 to 1."""
 r=np.random.default_rng(seed);a=r.uniform(-30,1500,n);u=r.choice([-1,1],n)*r.uniform(8,34+far,n);x,y,_=R.cross(a,u);e,st,h=beside(x,y);z=ht(x,y);k=.8;sl=np.hypot(ht(x+k,y)-ht(x-k,y),ht(x,y+k)-ht(x,y-k))/(2*k)
 ok=(e>near)&(e<far)&(sl<steep)&(z>2.5)&(r.random(n)<want(x,y,z,e,st))&(np.hypot(x-R.DRAIN[0],y-R.DRAIN[1])>R.DRAIN[2]-4)
 ok&=~((x[:,None]-things[:,0])**2+(y[:,None]-things[:,1])**2<things[:,2]**2).any(1)
 for j in R.J:p=np.array(R.line(j)[:2]);t=float(R.line(j)[2]);l=(x-p[0])*cos(t)+(y-p[1])*sin(t);v=(x-p[0])*sin(t)-(y-p[1])*cos(t);ok&=~((l>-24)&(l<30)&(abs(v)<34))
 c0=STREAM;v=u-c0[0];ok&=~((a<R.J[0]+6)&(abs(v)<c0[1]+1.2))
 x,y,z=x[ok],y[ok],z[ok];m=len(x);return np.c_[r.integers(0,3,m)+AT[kind+'_00'],x,y,z-.04,r.uniform(0,6.28,m),r.uniform(*size,m)]
wet=lambda st:(st>R.FLOOD[0]-4)&(st<R.FLOOD[1]);patch=lambda x,y,s,seed:ease(-.1,.7,cloud(x,y,s,seed))
small=[scatter(26000,'Tuft',.6,30,(.9,1.7),1,lambda x,y,z,e,st:(.16+.84*patch(x,y,16,31))*ease(34,4,e)*.62),
 scatter(16000,'Reed',.3,5.5,(.8,1.35),2,lambda x,y,z,e,st:wet(st)*(cloud(x,y,13,32)>.15)*ease(6,1.,e)*.9),
 scatter(9000,'Bush',4,62,(.9,1.9),3,lambda x,y,z,e,st:(cloud(x,y,26,33)>.2)*.36),
 scatter(5000,'Fern',2,30,(.9,1.5),4,lambda x,y,z,e,st:(cloud(x,y,18,34)>.3)*.42)]
small=np.vstack(small)
# the forest: clouds of maples and birches between the firs
had=set(bpy.data.objects)
with bpy.data.libraries.load(os.path.join(RACE,'race-drain.blend')) as (a,b):b.collections=[n for n in a.collections if n[:2]=='05']
P=np.array([o.location[:2] for o in b.collections[0].objects if o.type=='MESH']);n=cloud(P[:,0],P[:,1],70,41)*3;g=rng.random(len(P));trees=np.full(len(P),-1)
for name,ok in (('MapleGold',(n>.5)&(g<.75)),('MapleRed',(n<-.7)&(g<.7)),('Birch',(abs(n)<.45)&(g<.45))):trees[ok]=AT[name+'_00']+rng.integers(0,3,ok.sum())
np.savez_compressed(os.path.join(HERE,'plants.npz'),kinds=np.array(KINDS_),small=small.astype('f'),trees=trees.astype('i2'))
print('  small plants',{k:int(np.isin(small[:,0],[AT[f'{k}_0{i}'] for i in range(3)]).sum()) for k in ('Tuft','Reed','Bush','Fern')},'trees',{k:int(np.isin(trees,[AT[f'{k}_0{i}'] for i in range(3)]).sum()) for k in ('MapleGold','MapleRed','Birch')},'of',len(P));fresh()
