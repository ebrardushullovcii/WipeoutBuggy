"""The submarine Optimist: surfaced where there's nothing to surface from. Metres, Z up, bow along +X, origin on the sand in the middle.

  blender -b --factory-startup --python-exit-code 1 -P build.py          writes submarine-optimist.blend next to this file

Two meshes: 'Submarine Optimist' stops the car, 'Submarine Optimist • trim' is only to look at.
Cars drive over the hull, so its shape comes from one formula, height(). Every painted line on it follows that shape."""
import bpy,sys,os
HERE=os.path.dirname(os.path.abspath(__file__));LOOK=os.path.join(HERE,'../../look');sys.dont_write_bytecode=True;sys.path.insert(0,LOOK)
bpy.ops.wm.read_factory_settings(use_empty=True)
from brush import *
from town import SEA,SEA2,DEEP,FOAM,WOOD,NIGHT
from harbour import BRASS,RED,GOLD
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
DUSK='5b2233';YELLOW='ffc52e'
font=bpy.data.fonts.load(os.path.join(HERE,'../../../screens/fonts/BowlbyOne-Regular.ttf'))

# ---- The shape of the hull
HIGH,STEEP,LONG,SPINE=3.9,45,16.,3.8                                    # height, steepest slope in degrees, half the length, half of the straight part
def profile():
 """Slope from the middle of the back to the sand: rounds off, stays even, runs out flat. Returns half the width and the height at every point."""
 top,foot,a,b=tan(radians(STEEP)),.2,2.2,2.1;lo,hi=a+b,12.
 for _ in range(50):
  w=(lo+hi)/2;y=np.linspace(0,w,3001);k=np.clip((y-(w-b))/b,0,1);s=np.tan(radians(STEEP)*np.minimum(y/a,1)**1.3)+(foot-top)*k*k*(3-2*k);z=np.r_[0,-np.cumsum((s[1:]+s[:-1])/2*np.diff(y))];lo,hi=(w,hi) if -z[-1]<HIGH else (lo,w)
 return w,y,z+HIGH
WIDE,PY,PZ=profile();ARC=np.r_[0,np.cumsum(np.hypot(np.diff(PY),np.diff(PZ)))]          # ARC: metres along the skin, from the middle down
height=lambda y:float(np.interp(y,PY,PZ))
OUT=[(.75,-.5),(1.2,-3.)]                                              # under the sand: how far out, how high
def around(ns=10,ne=28):
 """One walk round the hull: (which end of the spine, cos, sin) for every corner."""
 t=np.linspace(0,pi,2001);l=np.r_[0,np.cumsum(np.hypot(np.diff((LONG-SPINE)*np.sin(t)),np.diff(WIDE*np.cos(t))))];T=np.interp(np.arange(ne)*l[-1]/ne,l,t);q=[]      # even steps round the ends
 for s in (-1,1):                                                      # the side at Y < 0 runs towards the bow
  q+=[(-s*(-1+2*i/ns),0.,float(s)) for i in range(ns)];q+=[(-s*1.,-s*sin(a),s*cos(a)) for a in T]
 return q
WALK=around();N=len(WALK)
def spot(r,i):
 """Corner i on the line r: 0 is the spine, 1 the edge of the sand, above that it goes underground."""
 p,c,s=WALK[i%N]
 if r<=1:return (SPINE*p+r*(LONG-SPINE)*c,r*WIDE*s,height(r*WIDE))
 d,z=OUT[int(round(r))-2];return (SPINE*p+(LONG-SPINE+d)*c,(WIDE+d)*s,z)
def hull():
 b=Batch(1);wave=lambda i,a=.022:a*sin(tau*15*i/N);line=.77
 rows=[lambda i:0.,lambda i:.115,lambda i:.142,lambda i:.2,lambda i:.265,lambda i:.335,lambda i:.45,lambda i:.69,lambda i:line-.022+wave(i),lambda i:line+.022+wave(i),lambda i:.86,lambda i:.93,lambda i:1.,lambda i:2.,lambda i:3.]
 pts=[];key={};idx=[]
 for f in rows:
  L=[]
  for i in range(N):
   p=spot(f(i),i);k=tuple(round(q,4) for q in p)
   if k not in key:key[k]=len(pts);pts.append(p)
   L.append(key[k])
  idx.append(L)
 deep=lambda p:mix(SEA2,mix(SEA,DEEP,min(max((3.1-p.z)/1.3,0),1)),min(max((3.8-p.z)/.75,0),1))
 belly=lambda p:mix(RED,DUSK,.42*(1-min(max(p.z/.9,0),1)))
 F=[];C=[]
 for k in range(len(rows)-1):
  for i in range(N):
   j=(i+1)%N;f=[idx[k][i],idx[k+1][i],idx[k+1][j],idx[k][j]];f=[q for n,q in enumerate(f) if q!=f[n-1]]
   if len(f)<3:continue
   if k<1:c=mix(WOOD[(i*7)%3],FOAM,.12)                                  # planks to walk on
   elif k==1:c=FOAM
   elif k<8:t=(1.,.9,1.07,.95)[((i+(3 if k<5 else 0))//6*(3 if k<5 else 1)+(k<5))%4];c=lambda p,t=t:np.clip(deep(p)*t,0,1)       # steel plates, no two alike
   elif k==8:c=FOAM                                                    # where the water should be
   else:c=belly
   F.append(f);C.append(c)
 b.add(pts,F,C,True,None,.012);return b
TX,TL,TW=-5.,2.6,1.2                                                   # the tower: middle, half its length, half its width
def oval(k,z,n=20,grow=0.):
 """A rounded box seen from above."""
 e=2/2.9;f=lambda q:copysign(abs(q)**e,q);return [(TX+(TL*k+grow)*f(cos(tau*(i+.5)/n)),(TW*k+grow)*f(sin(tau*(i+.5)/n)),z) for i in range(n)]
FLOOR=6.55
def tower():
 b=Batch(2);n=20;L=[(1.,2.6),(1.,4.15),(.985,4.3),(.93,6.2),(.95,6.3),(1.02,6.5),(1.02,6.9),(.98,7.),(.88,7.),(.86,FLOOR)]
 C=[RED,mix(RED,'ffffff',.25),FOAM,GOLD,mix(GOLD,'ffffff',.15),RED,mix(RED,'ffffff',.3),mix(RED,'ffffff',.2),mix(RED,DUSK,.45)];P=[p for k,z in L for p in oval(k,z,n)]
 F=[[r*n+i,r*n+(i+1)%n,r*n+n+(i+1)%n,r*n+n+i] for r in range(len(L)-1) for i in range(n)];m=(len(L)-1)*n
 b.add(P,F+[[m+i for i in range(n)]],[C[r] for r in range(len(L)-1) for i in range(n)]+[WOOD[1]],False,None,.02);return b

# ---- Paint and letters that lie on the hull
class Skin:
 """Finds the surface of what is already built, so trim can lie on it."""
 def __init__(s,*batches):
  P=[];F=[]
  for b in batches:o=len(P);P+=b.v;F+=[tuple(o+q for q in f) for f in b.f]
  s.t=BVHTree.FromPolygons(P,F)
 def down(s,x,y):p,n,_,_=s.t.ray_cast(V((x,y,20)),V((0,0,-1)));return p,n
 def side(s,x,z,k):p,n,_,_=s.t.ray_cast(V((x,20*k,z)),V((0,-k,0)));return p,n
def flank(skin,k,x0,mid):
 """On the round side of the hull. k: -1 or 1, mid: metres along the skin from the middle of the back. Returns (u, v, out) -> point."""
 def put(u,v,d):
  y=float(np.interp(mid-v,ARC,PY));p,n=skin.down(x0-k*u,k*y);return p+n*d
 return put
def wall(skin,k,x0,z0):
 """On the side of the tower."""
 def put(u,v,d):p,n=skin.side(x0-k*u,z0+v,k);return p+n*d
 return put
def flat(M):return lambda u,v,d:M@V((u,v,d))
def frame(put,u=0.,v=0.):
 """A flat place on a round surface: u to the right, v up, then out."""
 o=put(u,v,0);x=(put(u+.2,v,0)-put(u-.2,v,0)).normalized();y=put(u,v+.2,0)-put(u,v-.2,0);z=x.cross(y).normalized();y=z.cross(x);return Matrix.Translation(o)@Matrix((x,y,z)).transposed().to_4x4()
def simple(P,tol):
 """Fewer points on a closed outline: everything closer than tol to a straight line goes. Sharp corners stay."""
 def cut(Q):
  if len(Q)<3:return Q[:1]
  a,b=Q[0],Q[-1];d=b-a;L=d.length;far=[abs(d.x*(q.y-a.y)-d.y*(q.x-a.x))/L if L>1e-9 else (q-a).length for q in Q[1:-1]];i=max(range(len(far)),key=far.__getitem__);return cut(Q[:i+2])+cut(Q[i+1:]) if far[i]>tol else Q[:1]
 n=len(P);turn=lambda i:(P[i]-P[i-1]).angle(P[(i+1)%n]-P[i],0.);K=[i for i in range(n) if turn(i)>.6]
 if len(K)<2:K=[0,max(range(n),key=lambda i:(P[i]-P[0]).length)]
 return [q for a,b in zip(K,K[1:]+[K[0]+n]) for q in cut([P[i%n] for i in range(a,b+1)])]
def words(b,put,parts,width,height,u=0.,v=0.,d=.05,sides=False,tol=.03,edge=None):
 """One line in the game's own letters, fitted into width x height. parts: (text, colour) one after the other. sides: letters as thick as d."""
 cu=bpy.data.curves.new('t','FONT');cu.body=''.join(t for t,_ in parts);cu.font=font;cu.size=1;cu.space_character=1.04;n=0
 for i,(t,_) in enumerate(parts):
  cu.materials.append(None)
  for c in cu.body_format[n:n+len(t)]:c.material_index=i
  n+=len(t)
 o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();out=[]
 for q in o.to_curve(bpy.context.evaluated_depsgraph_get()).splines:
  B=q.bezier_points;Q=[]
  for i,e in enumerate(B):
   f=B[(i+1)%len(B)]
   for t in (0,.25,.5,.75):
    r=e.co*(1-t)**3+e.handle_right*3*t*(1-t)**2+f.handle_left*3*t*t*(1-t)+f.co*t**3
    if not Q or (r-Q[-1]).length>.012 and (r-Q[0]).length>.012:Q.append(r)
  if max((r-Q[0]).length for r in Q)>.03:out.append((q.material_index,simple(Q,tol)))      # the font has a few crumbs
 o.to_curve_clear();bpy.data.objects.remove(o);bpy.data.curves.remove(cu);A=[p for _,Q in out for p in Q]
 lo=[min(p[i] for p in A) for i in (0,1)];hi=[max(p[i] for p in A) for i in (0,1)];k=min(width/(hi[0]-lo[0]),height/(hi[1]-lo[1]));at_=lambda p,z:put(u+(p.x-(lo[0]+hi[0])/2)*k,v+(p.y-(lo[1]+hi[1])/2)*k,z)
 for i,(_,col) in enumerate(parts):
  L=[Q for m,Q in out if m==i];E=[];rings=[]
  for Q in L:rings.append(list(range(len(E),len(E)+len(Q))));E+=[q.to_2d() for q in Q]
  E,_,T,*_=delaunay_2d_cdt(E,[],rings,1,1e-6);inside=lambda x,y:sum((Q[j].y>y)!=(Q[j-1].y>y) and x<(Q[j-1].x-Q[j].x)*(y-Q[j].y)/(Q[j-1].y-Q[j].y)+Q[j].x for Q in L for j in range(len(Q)))%2
  F=[f if (E[f[1]]-E[f[0]]).cross(E[f[2]]-E[f[0]])>0 else f[::-1] for f in T if inside(*(sum((E[q] for q in f),V((0,0)))/3))];b.add([at_(p,d) for p in E],F,col,False,None,0)
  if not sides:continue
  for Q in L:
   n=len(Q);S=[]
   for j in range(n):                                                 # the side looks away from the ink
    a,c=Q[j],Q[(j+1)%n];m=(a+c)/2;e=(c-a).normalized()*1e-4;S.append([j,(j+1)%n,n+(j+1)%n,n+j][::1 if inside(m.x-e.y,m.y+e.x) else -1])
   b.add([at_(p,z) for z in (-.03,d) for p in Q],S,edge or mix(col,DUSK,.3),False,None,0)
def plate(b,M,w,h,d,col,ch=.05,rim=.22):
 """A board with cut edges, without the back that nobody sees."""
 P=[(i*(w/2-q),j*(h/2-q),z) for q,z in ((0,-.12),(0,d-ch),(ch,d)) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
 b.add(P,[[8,9,10,11]]+[[4*r+i,4*r+(i+1)%4,4*r+4+(i+1)%4,4*r+4+i] for r in (0,1) for i in range(4)],[col]*5+[mix(col,'ffffff',rim)]*4,False,M,.015)
def patch(b,put,u,v,w,h,col,d=.02):
 """A stroke of paint on a round surface."""
 b.add([put(u+i*w/2,v+j*h/2,d) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[[0,1,2,3]],col,False,None,.01)

# ---- Only to look at
def buoy(b,M,r=.62,t=.15,n=12,m=5,every=3):
 P=[((r+t*cos(tau*j/m))*cos(tau*i/n),(r+t*cos(tau*j/m))*sin(tau*i/n),t*sin(tau*j/m)) for i in range(n) for j in range(m)]
 b.add(P,[[i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m] for i in range(n) for j in range(m)],[(FOAM,RED)[(i//every)%2] for i in range(n) for j in range(m)],True,M)
def porthole(b,br,M,r=.46):
 br.lathe([(r*1.3,-.25),(r*1.3,.07),(r*1.02,.11)],12,[BRASS[0],BRASS[1]],M,False,(False,False));b.add([(r*1.03*cos(tau*i/12),r*1.03*sin(tau*i/12),.108) for i in range(12)],[list(range(12))],NIGHT,False,M,0)
 b.add([(x*r,y*r,.122) for x,y in ((-.62,.05),(-.38,-.1),(.2,.62),(-.08,.7))],[[0,1,2,3]],mix(SEA2,'ffffff',.35),False,M,0)
def egg(b,M,c,r,n,m,col,tip=0.):
 """tip: pulls the end at -X up, for a duck's tail."""
 P=[(c[0]+r[0]*cos(pi*j/m),c[1]+r[1]*sin(pi*j/m)*cos(tau*i/n),c[2]+r[2]*sin(pi*j/m)*sin(tau*i/n)+tip*max(0,-cos(pi*j/m))**3) for j in range(m+1) for i in range(n)]
 b.add(P,[[j*n+i,j*n+(i+1)%n,j*n+n+(i+1)%n,j*n+n+i] for j in range(m) for i in range(n)],col,True,M,0,(c[0],c[1],c[2]+tip*.2))
def duck(b,br,M):
 """The captain. Looks along +X of M, 2 m tall with its cap."""
 low=lambda p:YELLOW;egg(b,M,(-.05,0,.42),(.98,.68,.56),12,8,low,.5);egg(b,M,(.42,0,1.22),(.47,.45,.45),12,7,low)
 for s in (-1,1):
  egg(b,M@at(-.16,s*.6,.52)@rot('Z',s*8)@rot('Y',14),(0,0,0),(.5,.14,.27),8,5,mix(YELLOW,'e8862a',.38),.1)
  E=M@at(.42,0,1.22)@rot('Z',s*36)@rot('Y',-14)                          # eyes sit on the head and look a little up
  b.lathe([(.16,.41),(.15,.455),(.09,.475)],10,'ffffff',E@rot('Y',90),False,(False,True));b.lathe([(.088,.47),(.075,.495)],8,NIGHT,E@at(0,-s*.02,.01)@rot('Y',90),False,(False,True));b.lathe([(.032,.49),(.028,.503)],5,'ffffff',E@at(0,-.03,.05)@rot('Y',90),False,(False,True))
 beak='f0662c';n=9                                                       # an open, cheerful beak
 up=[(.72,.27*cos(t),1.1+.15*sin(t)) for t in np.linspace(0,pi,n)];tip=[(1.14+.09*sin(t),.23*cos(t),1.19+.045*sin(t)) for t in np.linspace(0,pi,n)]
 b.add(up+tip,[[i,i+1,n+i+1,n+i] for i in range(n-1)]+[[n+i for i in range(n)],[0,n,2*n-1,n-1]],beak,False,M,0,(.93,0,1.2));b.add([(.68,-.22,1.06),(.68,.22,1.06),(1.08,.14,1.03),(1.08,-.14,1.03),(.62,-.16,.9),(.62,.16,.9)],[[0,1,2,3],[4,5,2,3],[0,3,4],[1,2,5]],mix(beak,DUSK,.25),False,M,0,(.9,0,1.02))
 K=M@at(.29,0,1.51)@rot('Y',-15)@rot('X',7)                              # the cap
 b.lathe([(.38,-.08),(.4,.12)],14,NIGHT,K,False,(True,False));b.lathe([(.4,.12),(.56,.27),(.53,.36),(.3,.42)],14,['ffffff',FOAM,'ffffff'],K,False,(False,True))
 v=[(r*cos(t),r*sin(t)*.95,z) for r,z in ((.36,.03),(.68,-.07)) for t in np.linspace(-1.05,1.05,7)];b.add(v+[(x,y,z-.05) for x,y,z in v],[[i,i+7,i+8,i+1] for i in range(6)]+[[14+i,15+i,22+i,21+i] for i in range(6)]+[[21+i,22+i,8+i,7+i] for i in range(6)]+[[0,14,21,7],[6,13,27,20]],NIGHT,False,K,0)
 br.lathe([(.11,0),(.09,.04)],6,GOLD,K@at(.405,0,.1)@rot('Y',75),False,(False,True))
def periscope(b,br):
 x=TX+1.45;top=10.35;br.lathe([(.52,FLOOR-.02),(.52,FLOOR+.4),(.4,FLOOR+.55),(.29,FLOOR+.55)],12,[BRASS[2],BRASS[1],BRASS[2]],at(x,0),False,(False,False))
 br.tube([(x,0,FLOOR+.4),(x,0,8.5)],.29,12,BRASS[0],None,True,False);b.lathe([(.35,8.3),(.35,8.55),(.35,8.8),(.35,9.05)],12,[RED,FOAM,RED],at(x,0),False)
 br.tube([(x,0,9.),(x,0,top-.55)],.24,12,BRASS[1],None,True,False)
 T=at(x,0,top)@rot('Z',-24);P=[(-.02,0,-.6),(0,0,-.22),(.1,0,.02),(.3,0,.14),(.55,0,.16)];br.tube(P,[.24,.3,.36,.4,.42],12,BRASS[0],T,True,True)
 H=T@at(.5,0,.16)@rot('Y',90);b.lathe([(.3,-.02),(.44,-.02),(.52,.06),(.52,.5),(.6,.56),(.6,.72),(.47,.74),(.47,.62)],14,[RED,RED,RED,FOAM,FOAM,FOAM,FOAM],H,False,(False,False))
 b.lathe([(.48,.66),(.34,.8),(0,.86)],14,lambda p:'2f7fb0',H,True,(False,False));b.add([(-.26,-.02,.835),(-.2,-.2,.845),(-.04,-.25,.85),(-.1,-.02,.875)],[[0,1,2,3]],'e4fbff',False,H,0,(0,0,0));b.lathe([(.16,.82),(.13,.885)],9,NIGHT,H,False,(False,True))
 # a lid over the eye: it has seen a lot of sand
 n=9;A=np.linspace(-pi/2,pi/2,n);ring=lambda r,z:[(-r*cos(t),r*sin(t),z) for t in A];b.add(ring(.62,.5)+ring(.62,.95)+ring(.5,.95)+ring(.5,.5),[[k*n+n+i,k*n+n+i+1,k*n+i+1,k*n+i] for k in range(3) for i in range(n-1)]+[[i,i+1,3*n+i+1,3*n+i] for i in range(n-1)]+[[3*n,2*n,n,0],[n-1,2*n-1,3*n-1,4*n-1]],RED,False,H,0);return x,top
def hatch(b,br):
 """Open, and there's an invitation inside the lid."""
 x=TX-.55;b.lathe([(.82,FLOOR-.02),(.82,FLOOR+.3),(.74,FLOOR+.36),(.62,FLOOR+.36),(.62,FLOOR+.3)],14,[RED,mix(RED,'ffffff',.25),RED,mix(RED,DUSK,.4)],at(x,0),False,(False,False));b.lathe([(.63,FLOOR+.31),(.6,FLOOR+.33)],14,NIGHT,at(x,0),False,(False,True))
 L=at(x-.92,0,FLOOR+.4)@rot('Y',78)@at(-.98,0,0)                          # lid: its inside looks forward and a little up
 b.lathe([(.8,-.2),(.95,-.1),(.95,.1),(.86,.14)],18,[RED,RED,mix(RED,'ffffff',.25)],L,False,(True,False));b.lathe([(.87,.135),(.84,.15)],18,FOAM,L,False,(False,True))
 T=L@rot('Z',90)@at(0,0,.15);f=flat(T)
 words(b,f,[('COME IN',DEEP)],1.3,.32,0,.24,.02);words(b,f,[("IT'S DRY",RED)],1.36,.34,0,-.2,.02)
 W=L@at(0,0,-.2)@rot('X',180);n=12;br.lathe([(.13,0),(.13,.22)],7,BRASS[1],W,False,(False,True));P=[((.46+.07*cos(tau*j/4))*cos(tau*i/n),(.46+.07*cos(tau*j/4))*sin(tau*i/n),.17+.07*sin(tau*j/4)) for i in range(n) for j in range(4)];br.add(P,[[i*4+j,((i+1)%n)*4+j,((i+1)%n)*4+(j+1)%4,i*4+(j+1)%4] for i in range(n) for j in range(4)],BRASS[0],True,W)
 for i in range(3):t=tau*i/3+.5;br.tube([(.08*cos(t),.08*sin(t),.17),(.46*cos(t),.46*sin(t),.17)],.05,4,BRASS[2],W,False,False)
def cloth(b,put,shape,col):
 """A flat piece of washing with two sides. shape: outline in (along the line, down). col: colour or list of (from, to, colour) stripes downwards."""
 E=[V(p) for p in shape];n=len(E)
 for s in (1,-1):
  T=[(E[i].x,E[i].y) for i in range(n)];P=[put(u,v,.03*s) for u,v in T];_,_,F,*_=delaunay_2d_cdt(E,[],[list(range(n))],1,1e-6)
  fix=lambda f:f if ((E[f[1]]-E[f[0]]).cross(E[f[2]]-E[f[0]])>0)==(s>0) else f[::-1]
  b.add(P,[fix(list(f)) for f in F],col,False,None,.02)
 b.add([put(p.x,p.y,z) for z in (.03,-.03) for p in E],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],mix(col,DUSK,.15),False,None,.02)      # the hem
def washing(b,w,px,skin):
 """The crew has time. The line runs from a pole behind the tower to one on the stern."""
 a=V((TX-TL-.12,0,9.5));e=V((-13.9,0,6.3));sag=lambda t:a.lerp(e,t)-V((0,0,.9*4*t*(1-t)));foot=skin.down(e.x,0)[0].z;L=(e-a).length
 for p,z in ((a,4.2),(e,foot-.2)):w.tube([(p.x,0,z),(p.x,0,p.z+.2)],[.13,.09],7,WOOD[1])
 w.tube([sag(i/12) for i in range(13)],.045,4,FOAM,None,False,False);w.tube([a,(px-.2,0,9.2)],.045,4,FOAM,None,False,False)
 def hang(t,wind):
  def put(u,v,d):p=sag(t+u/L);k=max(-v,0);return p+V((0,wind*k*.2+d,v))
  return put
 S=[(-.7,0),(.7,0),(1.05,-.62),(.72,-.8),(.56,-.52),(.56,-1.45),(-.56,-1.45),(-.56,-.52),(-.72,-.8),(-1.05,-.62)]        # a sailor's shirt
 p=hang(.23,1.);cloth(b,p,S,FOAM)
 for s in (1,-1):
  for v in (-.62,-.92,-1.22):P=[p(u*s,q,.045*s) for u,q in ((-.555,v-.075),(.555,v-.075),(.555,v+.075),(-.555,v+.075))];b.add(P,[[0,1,2,3]] if s<0 else [[0,1,2,3]],SEA,False,None,0,p(0,v,0))
 J=[(-.5,0),(.5,0),(.6,-1.75),(.12,-1.8),(0,-.72),(-.12,-1.8),(-.6,-1.75)];p=hang(.52,-1.);cloth(b,p,J,RED)                 # long johns
 for s in (1,-1):P=[p(u,v,.045*s) for u,v in ((-.16,-.2),(.16,-.2),(.16,-.52),(-.16,-.52))];b.add(P,[[0,1,2,3]],GOLD,False,None,0,p(0,-.36,0))
 K=[(-.17,0),(.17,0),(.17,-.62),(.48,-.72),(.48,-.95),(-.12,-.98),(-.17,-.8)]
 for t,c in ((.71,SEA),(.83,GOLD)):cloth(b,hang(t,.8),K,c)
def propeller(br,skin,s):
 """Half in the sand, where it has never moved anything."""
 o=V((-15.2,s*3.1,.5));a=skin.down(-12.,s*2.5)[0]-V((0,0,.1));M=Matrix.Translation(o)@(o-a).to_track_quat('Z','Y').to_matrix().to_4x4();br.tube([(0,0,-(o-a).length),(0,0,.1)],.2,8,BRASS[2],M,True,True);br.lathe([(.34,.0),(.36,.35),(.24,.62),(0,.78)],10,[BRASS[1],BRASS[0],BRASS[1]],M,True,(True,False))
 for q in range(4):
  B=M@rot('Z',90*q+20)@at(0,0,.18)@rot('X',28);O=[(.25,-.16),(.7,-.42),(1.15,-.46),(1.45,-.2),(1.45,.18),(1.15,.42),(.7,.36),(.25,.16)];n=8
  br.add([(x,y,z) for z in (-.05,.05) for x,y in O],[list(range(n))[::-1],[n+i for i in range(n)]]+[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],[BRASS[0],BRASS[1]]+[mix(BRASS[1],'ffffff',.2)]*n,False,B,.02)
def anchor(br,M):
 br.tube([(0,-.75,.1),(0,.6,.1)],.09,6,BRASS[0],M,False);br.tube([(-.38,.36,.1),(.38,.36,.1)],.075,6,BRASS[1],M,False)
 br.tube([(.72*cos(t),-.12+.66*sin(t),.1) for t in np.linspace(pi*1.08,pi*1.92,7)],.1,6,BRASS[0],M,False)
 for s in (-1,1):br.add([(s*.7,-.02,.1),(s*.95,-.34,.1),(s*.45,-.36,.1),(s*.69,-.3,.24),(s*.69,-.3,-.02)],[[0,1,3],[0,3,2],[1,2,3],[0,4,1],[0,2,4],[1,4,2]],BRASS[1],False,M,0,(s*.7,-.27,.1))
 n=9;br.add([((.17+.05*cos(tau*j/4))*cos(tau*i/n),.77+(.17+.05*cos(tau*j/4))*sin(tau*i/n),.1+.05*sin(tau*j/4)) for i in range(n) for j in range(4)],[[i*4+j,((i+1)%n)*4+j,((i+1)%n)*4+(j+1)%4,i*4+(j+1)%4] for i in range(n) for j in range(4)],BRASS[1],True,M)
def ladder(br,skin,k):
 for z in (4.55,5.1,5.65,6.2,6.75):
  a,b=(skin.side(x,z,k)[0] for x in (TX+1.5,TX+2.05));o=V((0,k*.2,0));br.tube([a,a+o,b+o,b],.055,4,BRASS[1],None,False,False)
def trim(skin):
 b,br,w=Batch(11),Batch(12),Batch(13)
 for k in (-1,1):
  f=flank(skin,k,.6,4.15);words(b,f,[('DIVES:',FOAM),(' ',FOAM),('0',GOLD)],9.8,1.8,0,0,.1,True,.017)
  g=flank(skin,k,.6,6.5);words(b,g,[('FILL TO HERE',FOAM)],4.6,.44,0,0,.03,False,.02)
  for u in (-3.15,3.15):                                                # two arrows that point at the line
   P=[g(u+x,y,.03) for x,y in ((-.09,-.24),(.09,-.24),(.09,.02),(.27,.02),(0,.34),(-.27,.02),(-.09,.02))];b.add(P,[[0,1,2,6],[5,6,2,3,4]],GOLD,False,None,0)
  for x,m in ((-6.8,3.8),(-8.8,3.5),(-10.7,3.),(7.8,3.65),(9.7,3.2)):porthole(b,br,frame(flank(skin,k,x,m)),.46)
  anchor(br,frame(flank(skin,k,11.8,3.3)))
  t=wall(skin,k,TX-.3,5.42);words(b,t,[('OPTIMIST',DEEP)],3.2,.95,.0,.0,.05,False,.04)
  buoy(b,wall_frame(skin,k,TX-1.45,4.62),.29,.1,12,4)
  ladder(br,skin,k);propeller(br,skin,k)
 for s in (-1,1):                                                       # the tower looks ahead
  p,n,_,_=skin.t.ray_cast(V((6,s*.5,5.45)),V((-1,0,0)));porthole(b,br,Matrix.Translation(p)@n.to_track_quat('Z','Y').to_matrix().to_4x4(),.3)
 px,_=periscope(b,br);hatch(b,br);washing(b,w,px,skin)
 p,n=skin.down(10.6,0);q=(n*.55+Z*.45).normalized();M=Matrix.Translation(p)@Matrix((q.cross(Y)*-1,Y,q)).transposed().to_4x4();buoy(b,M@at(0,0,.12),.82,.2,16,6,2);duck(b,br,M@at(-.02,0,.02)@rot('Z',-14))
 return {'enamel':b,'brass':br,'cedar':w}
def wall_frame(skin,k,x,z):return frame(wall(skin,k,x,z))

# ---- Same numbers as in look/build.py, so both files hold the same materials
MATS=dict(enamel=('Redwater enamel',.98,.42,0,.014),cedar=('Redwater cedar',1.5,.66,0,.024),brass=('Redwater brass',.7,.27,0,.01));mats={}
def save(name,parts,hard):
 one=Batch();slot=[];used=[]
 for k,b in parts.items():
  if k not in mats:
   mats[k]=painted(*MATS[k])
   if k=='brass':mats[k].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.35
  o=len(one.v);one.v+=b.v;one.f+=[tuple(o+q for q in f) for f in b.f];one.c+=b.c;one.sm+=b.sm;slot+=[len(used)]*len(b.f);used.append(k)
 me=one.save(name,mats[used[0]])
 for k in used[1:]:me.materials.append(mats[k])
 me.polygons.foreach_set('material_index',slot);me.update();ob=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(ob);ob['solid']=hard;return ob
if __name__=='__main__':
 s=bpy.context.scene;s.name='Submarine Optimist';s.unit_settings.system='METRIC';h,t=hull(),tower();skin=Skin(h,t);both=Batch()
 for b in (h,t):o=len(both.v);both.v+=b.v;both.f+=[tuple(o+q for q in f) for f in b.f];both.c+=b.c;both.sm+=b.sm
 save('Submarine Optimist',{'enamel':both},1);save('Submarine Optimist • trim',trim(skin),0)
 for f in list(bpy.data.fonts):bpy.data.fonts.remove(f)
 bpy.ops.outliner.orphans_purge(do_recursive=True);tri=lambda m:sum(len(p.vertices)-2 for p in m.polygons);print('WIDTH %.2f'%(2*WIDE),'TRIANGLES',{o.name:tri(o.data) for o in s.objects},sum(tri(o.data) for o in s.objects))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'submarine-optimist.blend'),compress=True)
