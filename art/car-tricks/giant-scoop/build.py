"""The ice cream truck's giant scoop: python build.py        Writes giant-scoop.blend and giant-scoop-lods.blend.

Three stages on the same spot, the splat, and one blob to throw around when it bursts. Built with the tools of the dam's pieces.
Strawberry outside, vanilla under it, mint in the middle: the colour says how much is left."""
import os,sys
OWN=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(OWN,'../../map-dam/pieces'),os.path.join(OWN,'..')]
from kit import *
import kit,bmesh
from split import split
from mathutils import Euler
KINDS.update(ice=('Ice cream',0,.36),waffle=('Waffle',0,.62),paper=('Scoop flag',0,.55))
PINK,PINK2,VANILLA,MINT,CHOC='ff6f96','ff9db5','fff0cf','7fe0bf','5b3426'
WAFFLE,WAFFLE2,WAFFLE3='e9a24c','c67a2c','f6c47c'
SPRINKLES=('ffffff','ffc93a','35bde0','5b3426','a95cf2')

def ring(b,P,n,col,close_top=None,close_bottom=None):
 """Rows of n points each, from top to bottom, closed around, with a point at either end. So there is no seam."""
 m=len(P)//n;F=[[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n] for j in range(m-1) for i in range(n)];P=list(P)
 if close_top is not None:P.append(close_top);F+=[[len(P)-1,i,(i+1)%n] for i in range(n)]
 if close_bottom is not None:P.append(close_bottom);F+=[[len(P)-1,(m-1)*n+(i+1)%n,(m-1)*n+i] for i in range(n)]
 b.add(P,F,col,True,None,0)
def cut(P,F,col,inner,cutters,out,n=12,m=9):
 """Bites with crisp edges: takes balls out of a closed shape. cutters: (middle, radius). inner: paint of what comes to light."""
 n,m=seg(n,4 if level()>2 else 5),seg(m,3);sc=bpy.context.scene;me=bpy.data.meshes.new('q');me.from_pydata([tuple(p) for p in P],[],F);a=bpy.data.objects.new('q',me);sc.collection.objects.link(a);me.materials.append(None);bm=bmesh.new()
 for c,r in cutters:
  M=Matrix.Translation(c)@Euler((c[0]*3,c[1]*5,c[2]*7)).to_matrix().to_4x4();bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=m,radius=r,matrix=M)
 k=bpy.data.meshes.new('k');bm.to_mesh(k);bm.free();k.materials.append(None);k.materials.append(None);k.polygons.foreach_set('material_index',[1]*len(k.polygons));me.materials.append(None);b=bpy.data.objects.new('k',k);sc.collection.objects.link(b)
 w=a.modifiers.new('w','BOOLEAN');w.object=b;w.operation='DIFFERENCE';w.solver='EXACT';w.use_self=True;w.material_mode='INDEX';bpy.context.view_layer.update();e=a.evaluated_get(bpy.context.evaluated_depsgraph_get());g=e.to_mesh();V_=[v.co.copy() for v in g.vertices]
 def new(p):
  """Did a bite make this face? Then it looks at the middle of that bite."""
  return any(abs((p.center-V(c)).length-r)<.14*r and p.normal.dot(V(c)-p.center)>.5*r for c,r in cutters)
 kind=[new(p) for p in g.polygons];g.calc_loop_triangles()
 for i,c in ((0,col),(1,inner)):
  f=[list(t.vertices) for t in g.loop_triangles if kind[t.polygon_index]==(i==1)];u=sorted({q for x in f for q in x});t={q:z for z,q in enumerate(u)}
  if f:out.add([V_[q] for q in u],[[t[q] for q in x] for x in f],c,True,None,0)
 e.to_mesh_clear();bpy.data.objects.remove(a);bpy.data.objects.remove(b)
def rows(P,n,top,bot):
 m=len(P)//n;k=len(P);return list(P)+[top,bot],[[j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n] for j in range(m-1) for i in range(n)]+[[k,i,(i+1)%n] for i in range(n)]+[[k+1,(m-1)*n+(i+1)%n,(m-1)*n+i] for i in range(n)]
def bite(a,e,reach,size,teeth=4,k=.27):
 """One big mouthful: a hollow with round tooth marks along its lower edge. a, e: direction in degrees, 0 is the front."""
 a,e=radians(a-90),radians(e);d=V((cos(a)*cos(e),sin(a)*cos(e),sin(e)));s=d.cross(Z).normalized();u=s.cross(d);out=[(d*(reach+size*.30),size)]
 for i in range(teeth):w=pi*(-.02+1.04*i/(teeth-1));out.append((d*(reach+.04)+s*(cos(w)*size*.88)-u*(sin(w)*size*.80),k*size/.5))
 return out
def skin(p):return mix(mix(PINK,PINK2,step(.35,.7,noise3(p,1.7))),'e8486f',.45*(1-step(.05,.55,p[2])))
def inside(c,rad,first=.50):
 """Vanilla, and mint where a bite went deep."""
 return lambda p:mix(VANILLA,MINT,step(first,first+.05,rad-(V(p)-V(c)).length+.10*(noise3(p,3.)-.5)))
def ball(b,c,rad,bites=(),n=54,m=33):
 """A scoop with the ragged foot that the spoon leaves, standing on the ground."""
 n,m=seg(n),seg(m,5);c=V(c)
 def R(d):
  a=atan2(d.y,d.x);z=d.z;r=rad*(1+.012*sin(4*a+3*z)+.018*sin(9*a-7*z)*(1-abs(z))+.05*(noise3(V(d)*2+V((5,5,5)),1.6)-.5));low=(c.z-.03)/max(-z,1e-6) if z<0 else 9.
  foot=exp(-((z+.70)/.17)**2);r*=1+foot*(.20+.055*sin(8*a)+.05*sin(13*a+1));return min(r,low)
 P=[]
 for j in range(1,m+1):
  t=pi*(j/(m+1))**.94
  for i in range(n):a=tau*i/n;d=V((sin(t)*cos(a),sin(t)*sin(a),cos(t)));P.append(c+d*R(d))
 top,bot=c+Z*R(Z),c-Z*R(-Z);far=lambda d:(R(d),min((q-(c+d*R(d))).length-k for q,k in bites) if bites else 9.)
 if bites:cut(*rows(P,n,top,bot),skin,inside(c,rad),[(c+q,k) for q,k in bites],b);far=lambda d:(R(d),min(((c+q)-(c+d*R(d))).length-k for q,k in bites))
 else:ring(b,P,n,skin,top,bot)
 return c,far
def core(b,row,lean,bites=(),n=36):
 """What is left at the end: an apple core, but ice cream. row: (height, radius)."""
 n=seg(n);m=seg(24,5);z0,z1=row[0][0],row[-1][0];P=[];to=lambda p:V((p[0]+lean*p[2]**2*.16,p[1],p[2]))
 for j in range(m):
  z=z1+(z0-z1)*j/(m-1);i=max(k for k in range(len(row)-1) if row[k][0]<=z+1e-9);u=(z-row[i][0])/(row[i+1][0]-row[i][0]);u=u*u*(3-2*u);r0=row[i][1]*(1-u)+row[i+1][1]*u
  for k in range(n):a=tau*k/n;r=r0*(1+.03*sin(7*a+2*z)+.05*sin(5*a)*step(.5,.0,z));P.append(to((r*cos(a),r*sin(a),z)))
 mid=lambda p:hypot(p[0]-lean*p[2]**2*.16,p[1]);deep=lambda p:mix(MINT,VANILLA,step(.55,.60,mid(p)+.08*(noise3(p,3.)-.5)))
 cut(*rows(P,n,to((0,0,z1+.02)),V((0,0,z0-.01))),skin,deep,[(to(q),k) for q,k in bites],b)
def puddle(b,R,h,seed,cols,lobes=9,wild=.16,n=56,skirt=.60):
 """Melted ice cream on the ground. It goes a little into the ground, so it also lies well on a slope."""
 q=Random(seed);ph=[q.uniform(0,tau) for _ in range(4)];n=seg(n,10);T=(.16,.42,.68,.86,.95,1.) if level()<2 else (.5,.9,1.);H=(1.,.96,.85,.7,.42,0) if level()<2 else (.9,.6,0);P=[];K={}
 def edge(a):return R*(1+wild*(.6*sin(lobes*a+ph[0])+.5*sin((lobes-4)*a+ph[1])+.4*sin(2*a+ph[2])))
 for t,k in zip(T,H):
  for i in range(n):a=tau*i/n;p=V((edge(a)*t*cos(a),edge(a)*t*sin(a),h*k+.012));P.append(p);K[tuple(round(x,5) for x in p)]=(t,a)
 for i in range(n):a=tau*i/n;p=V((edge(a)*1.0*cos(a),edge(a)*1.0*sin(a),-skirt));P.append(p);K[tuple(round(x,5) for x in p)]=(1.,a)
 def col(p):
  t,a=K.get(tuple(round(x,5) for x in p),(0,0));w=t+.10*sin(3*a+ph[3])+.10*(noise3(p,1.2)-.5);i=min(max(w,0),.999)*len(cols);j=int(i);return mix(cols[j],cols[min(j+1,len(cols)-1)],step(.55,1.,i-j))
 ring(b,P,n,col,V((0,0,h+.012)));return edge
def cone(b,M,L=2.45,R=1.0,cells=12,rows=7,broken=False):
 """A waffle cone with real dents. Its opening is at M, the tip points along +Z."""
 N=max(6,int(cells*(1,.8,.6,.5)[level()]))*2;K=max(3,int(rows*(1,.8,.6,.45)[level()]))*2
 def at_(a,k,d=0.):
  k=min(max(k,0),K);t=(k/K)*.95;r=(R+.02)*(1-t)**.94-d;w=tau*a/N;r+=(0.05*sin(3*w) if broken and k==0 else 0);return V((r*cos(w),r*sin(w),L*t+(-.20+.13*sin(5*w)+.07*sin(8*w+1) if broken and k==0 else 0)))
 for k in range(0,K+1):
  for a in range(N):
   if (a+k)%2==0:continue
   C=[(a,k-1),(a+1,k),(a,k+1),(a-1,k)];P=[at_(*c) for c in C];shut=k in (0,K)
   if level()>1 or shut:
    b.add(P,[[0,1,2,3]] if not shut else [[1,2,3]] if k==0 else [[0,1,3]],WAFFLE if shut else mix(WAFFLE,WAFFLE2,.35),False,M,.05,V((0,0,L*.4)));continue
   m=sum(P,V())/4;I=[at_(a+(c[0]-a)*.66,k+(c[1]-k)*.66,.055*(1-.6*k/K)) for c in C]
   b.add(P+I,[[4,5,6,7]]+[[q,(q+1)%4,4+(q+1)%4,4+q] for q in range(4)],[WAFFLE2]+[WAFFLE,WAFFLE,WAFFLE3,WAFFLE3],False,M,.05)
 b.lathe([(R*.075,L*.945),(R*.066,L*.975),(R*.035,L*1.0)],10,WAFFLE,M,True,(False,True))
 for z,w,h in ((-.03,.07,.17),):                                       # the thick lip around the opening
  if not broken:b.lathe([(R-.06,z),(R+w,z),(R+w+.02,z+h*.5),(R+w-.01,z+h),(R-.02,z+h)],26,WAFFLE,M,True,(False,False))
 if broken:                                                              # you can look into it
  P=[M@((at_(i-1,0)+at_(i+1,0))/2 if k==0 and i%2 else at_(i,k,d)) for k,d in ((0,0),(1,.13),(K*.5,.12),(K-1,.03)) for i in range(N)];b.add(P,[[j*N+i,(j+1)*N+i,(j+1)*N+(i+1)%N,j*N+(i+1)%N] for j in range(3) for i in range(N)]+[[3*N+i for i in range(N)][::-1]],dark(WAFFLE2,.35),True,None,.03)
 else:                                                                   # what sticks to its opening
  n=seg(20);b.add([M@V(((R+.05)*cos(tau*i/n),(R+.05)*sin(tau*i/n),.0)) for i in range(n)],[list(range(n))[::-1]],mix(PINK,VANILLA,.4),False,None,0)
def sprinkles(b,spots,seed):
 q=Random(seed)
 if level()>1:return
 for i,(p,nor) in enumerate(spots if level()==0 else spots[::2]):
  M=Matrix.Translation(p)@V(nor).to_track_quat('Z','Y').to_matrix().to_4x4()@rot('Z',q.uniform(0,180));b.box((0,0,.015),(.24,.065,.065),SPRINKLES[i%5],M,.02)
def over(c,f,places):
 """Places on the ball: (angle, height angle) in degrees -> (point, direction). Bitten ones are left out."""
 out=[]
 for a,e in places:
  a_,e_=radians(a-90),radians(e);d=V((cos(a_)*cos(e_),sin(a_)*cos(e_),sin(e_)));r,q=f(d)
  if q>.10:out.append((c+d*(r-.01),d))
 return out
def cherry(b,p,r=.30,tip=(.25,.1,1.)):
 b.egg(p,(r,r*1.02,r*.94),16,10,'d9202f');t=V(tip).normalized();a=V(p)+t*r*.8;b.tube([a,a+t*r*.8+V((.06,0,.03)),a+t*r*1.6+V((.2,.03,.0))],.032,5,'6f8f2f')
def flag(b,ice,p,up,yaw,none=False,H=1.55,W=1.55,T=.86):
 """SERVES 1, on a cocktail stick. Both sides can be read. After the burst somebody has corrected it."""
 u=V(up).normalized();p=V(p);b.tube([p-u*.35,p+u*H],.045,7,'f3d7a0');b.egg(p+u*(H+.05),(.10,.10,.10),10,6,'f24a22');y=radians(yaw);s=V((cos(y),sin(y),0));s=(s-u*s.dot(u)).normalized();f=s.cross(u).normalized()   # f points at the reader when s runs to the right
 o=p+u*(H-T/2-.04)
 def cloth(x,h,d):t=(x+W/2)/W;return o+s*(x+W/2+.03)+u*(h-.10*t*t)+f*(.13*sin(t*3.4+.3)*t+d)
 n=seg(8,3);X=[-W/2+W*i/n for i in range(n+1)]
 for g in (1,-1):
  b.sheet((lambda x,h:cloth(x,h,.003)) if g>0 else (lambda x,h:cloth(-x,h,-.003)),X,[-T/2,T/2],'fff4d6')
  for h0,h1 in ((-T/2,-T/2+.07),(T/2-.07,T/2)):
   if level()<2:b.sheet((lambda x,h:cloth(x,h,.012)) if g>0 else (lambda x,h:cloth(-x,h,-.012)),X,[h0,h1],'f24a22')
 # words() draws on (right, up). The back runs the other way round, so it isn't mirrored
 for g in (1,-1):
  put=(lambda x,h,d:cloth(x,h,.012+d)) if g>0 else (lambda x,h,d:cloth(-x,h,-.012-d))
  if level()<3:
   words(b,put,'SERVES',W*.80,.25,'0e1b28',0,.17,.016,tol=.03);words(b,put,'1',W*.4,.34,'f24a22' if not none else '9aa3a6',-.30 if none else 0,-.16,.016,tol=.03)
   if none:
    words(b,put,'O',W*.4,.36,'f24a22',.26,-.16,.02,tol=.03);P=[(-.55,-.24),(-.50,-.30),(-.04,-.08),(-.09,-.02)];b.add([put(*q,.03) for q in P],[[0,1,2,3]],'f24a22',False,None,0)

PLACES=[(a+17*(i%3),e) for i,a in enumerate(range(0,360,33)) for e in (38,12)]+[(a,62) for a in (20,100,170,215,300)]
def fresh_():
 ice,wa,pa=Batch(3),Batch(4),Batch(5);puddle(ice,2.05,.10,2,[PINK,PINK,PINK2],9,.10);c,f=ball(ice,(0,0,1.42),1.52);cone(wa,at(.10,.02,2.52)@rot('Y',9)@rot('X',4));sprinkles(ice,over(c,f,PLACES),1);cherry(ice,(1.28,-1.42,.36))
 d=V((-.50,-.62,.60)).normalized();flag(pa,ice,c+d*f(d)[0],(-.32,-.22,1),0);return dict(ice=ice,waffle=wa,paper=pa)
BITES=bite(6,14,1.34,.60)+bite(74,24,1.34,.52)+bite(128,4,1.34,.62)+bite(186,22,1.34,.56)+bite(238,2,1.34,.60)+bite(290,26,1.34,.54)+bite(330,-14,1.36,.42,3)+bite(44,-20,1.36,.40,3)
def half():
 ice,wa,pa=Batch(6),Batch(7),Batch(8);puddle(ice,2.35,.12,5,[PINK,PINK2,VANILLA,PINK2],10,.13);c,f=ball(ice,(0,0,1.30),1.36,[q for q in BITES if level()<2 or q[1]>.35],n=36,m=21);cone(wa,at(.16,.03,2.16)@rot('Y',20)@rot('X',3));sprinkles(ice,over(c,f,PLACES),2);cherry(ice,(1.52,-1.34,.34),.29,(.7,.2,.7))
 d=V((-.74,-.40,.62)).normalized();flag(pa,ice,c+d*(f(d)[0]-.05),(-.42,-.10,1),4);return dict(ice=ice,waffle=wa,paper=pa)
def nearly():
 ice,wa,pa=Batch(9),Batch(10),Batch(11);puddle(ice,2.6,.14,8,[MINT,VANILLA,PINK2,PINK],11,.15);core(ice,[(.0,1.26),(.25,1.12),(.60,.84),(1.15,.68),(1.62,.72),(1.95,.96),(2.10,.96),(2.22,.72)],.52,[(V((cos(w)*(.92+.05*(i%2)),sin(w)*(.92+.05*(i%2)),1.12+.28*(-1)**i)),.50+.04*(i%3)) for i,w in enumerate(tau*i/9 for i in range(9)) if level()<3 or i%3==0])
 cone(wa,at(.40,0,2.10)@rot('Y',30)@rot('X',-6));cherry(ice,(1.62,-1.30,.33),.28,(.95,.1,.3));flag(pa,ice,(-1.10,-.80,.20),(-.52,-.10,1),4,False,2.15);return dict(ice=ice,waffle=wa,paper=pa)
def splat():
 ice,wa,pa=Batch(12),Batch(13),Batch(14);q=Random(4);n=seg(120,18);arms=[(tau*(i+q.uniform(-.28,.28))/12,(1.12,.55,.86,.70)[i%4]*q.uniform(.86,1.1),q.uniform(.085,.15)) for i in range(12)]
 def reach(a):return 1.75+1.75*max(k*exp(-(((a-w+pi)%tau-pi)/s)**2) for w,k,s in arms)
 T,H=(.14,.34,.55,.72,.86,.95,1.),(.36,.26,.17,.15,.24,.18,0.);P=[];K={}
 if level()>1:T,H=(.3,.75,1.),(.28,.17,0.)
 for t,h in zip(T,H):
  for i in range(n):a=tau*i/n;r=reach(a)*t;p=V((r*cos(a),r*sin(a),h+.012));P.append(p);K[tuple(round(x,5) for x in p)]=(t,a)
 for i in range(n):a=tau*i/n;r=reach(a);p=V((r*cos(a),r*sin(a),-.60));P.append(p);K[tuple(round(x,5) for x in p)]=(1.,a)
 def col(p):
  t,a=K.get(tuple(round(x,5) for x in p),(0.,0.));w=t*reach(a)/2.2+.16*sin(5*a+2.4*t)+.2*(noise3(p,1.1)-.5);return mix(mix(MINT,VANILLA,step(.38,.50,w)),mix(PINK,PINK2,noise3(p,2.)),step(.72,.86,w))
 ring(ice,P,n,col,V((0,0,.40)))
 if level()<3:
  for i,(w,k,s) in enumerate(arms[::1 if level()<2 else 3]):                                        # what flew further
   r=reach(w)+q.uniform(.22,.55);z=q.uniform(.15,.28);ice.egg((r*cos(w),r*sin(w),.0),(z*1.3,z*1.1,z*.62),12,6,[PINK,VANILLA,MINT,PINK2][i%4])
 cone(wa,at(.55,.55,.98)@rot('Z',-28)@rot('Y',101),2.45,1.0,12,7,True);cherry(ice,(-1.05,-.95,.46),.30,(-.5,-.2,.8));flag(pa,ice,(-.35,-.55,.30),(-.10,-.06,1),0,True,1.75);return dict(ice=ice,waffle=wa,paper=pa)
def blob():
 b=Batch(15);n,m=seg(10,3),seg(7,3);P=[]
 for j in range(1,m):
  for i in range(n):t,a=pi*j/m,tau*i/n;r=.26*(1+.16*sin(3*a+2*t)+.12*cos(4*t));P.append(V((r*sin(t)*cos(a),r*sin(t)*sin(a),r*1.1*cos(t))))
 ring(b,P,n,lambda p:mix(PINK,VANILLA,step(.02,.12,p[0]+.1*sin(20*p[2]))),V((0,0,.29)),V((0,0,-.29)));return dict(ice=b)
def low(f):
 def g():
  q=f()
  if level()<2:split(q['ice'])
  return q
 return g
MODELS={'Giant Scoop 1':low(fresh_),'Giant Scoop 2':low(half),'Giant Scoop 3':low(nearly),'Giant Scoop Splat':low(splat),'Giant Scoop Blob':blob}
if __name__=='__main__':deliver(OWN,'giant-scoop',MODELS,{})
