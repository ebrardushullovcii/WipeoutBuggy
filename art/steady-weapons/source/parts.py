# Takes finished geometry out of the scripts of the three weapons, so the merges are made of the very same characters. Run after kit.py by drivein.py and brigade.py.
def harvest(weapon,fn,*args):
 # runs one builder without making an object. Returns its B with all points, faces and bones
 ns=dict(globals());got=[]
 class Rig:pass
 class Taker(B):
  def make(s,name,*a,**k):got.append(s)
 ns.update(B=Taker,armature=lambda *a,**k:Rig(),empty=lambda *a,**k:None,absclip=lambda *a,**k:None,clip=lambda *a,**k:None);exec(open(SRC+'/%s.py'%weapon).read(),ns);ns[fn](*args);return got,ns
def add(b,g,M=I4,bone=None,skip=lambda region,p:False,swap={}):
 # puts harvested geometry into b, moved by M. bone: a new name for all its bones, or a function of the old one
 n=len(b.v);b.v+=[M@p for p in g.v];b.w+=[(bone(w) if callable(bone) else bone or w) for w in g.w]
 for f,(r,uv),m in zip(g.f,g.uv,g.mi):
  if skip(r,sum((g.v[i] for i in f),V((0,0,0)))/len(f)):continue
  b.f.append([i+n for i in f]);b.uv.append([swap.get(r,r),uv]);b.mi.append(m)
def scaled(K,bones):return {n:(V(h)*K,V(t)*K,p) for n,(h,t,p) in bones.items()}
def grown(K,D):
 # movements worked out at full size, for a rig of size K
 S,U=Matrix.Scale(K,4),Matrix.Scale(1/K,4);return {n:S@m@U for n,m in D.items()}
def resize(b,K):b.v=[p*K for p in b.v]
def helmet(b,c,k=1,rot=(-9,0,0),lamp=None):
 # the chief's: long neck guard, badge, and a blue light
 b.on(T(c,rot,k));b.ball((0,0,0),(.128,.140,.110),'red',18,8,z0=.5);b.loft([((0,.012,.004),X*.128,Y*.140),((0,.022,-.004),X*.172,Y*.192),((0,.022,-.013),X*.172,Y*.192),((0,.012,-.008),X*.126,Y*.138)],'red',20,False);b.ring((0,.004,.012),(.130,.142),.009,'gold',20,5)
 for a in(-50,0,50):R4=T(r=(0,a,0));b.tube([R4@V((0,.140*cos(t),.112*sin(t))) for t in(pi*i/8 for i in range(9))],[(.008,.012)]*9,'gold',5,up=X)
 b.on(T((0,-.142,.055),(-14,0,0))@FRONT());b.prism([(-.040,.040),(0,.056),(.040,.040),(.034,-.018),(0,-.042),(-.034,-.018)],.014,'gold',None,.004);b.prism(star(.024,.5),.020,'red',None,.002);b.M=b.stack.pop();b.M=b.stack.pop()
