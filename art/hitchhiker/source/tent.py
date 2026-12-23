# The tent that falls over him in Hitch_Off: its own small model that stands still. Origin where the hitchhiker's root is, opening towards -Y, he lies in it with head, thumb and feet outside
TY0,TY1=-1.36,.02
def tent(d):
 b=B();b.mat='paint';n=k_(d,10,5,2);m=k_(d,5,3,1)      # sections along, steps per side
 def sect(t,off=0):
  # t 0 front to 1 back: hem, wall, ridge, wall, hem. Nothing about it is straight
  y=TY0+(TY1-TY0)*t;h=1.36-.34*sin(pi*min(1,t*1.05))*.75-.16*t+.03*sin(9*t);rx=.05*sin(4*t+.5)-.10*t;w=(1.02-.10*t+.05*sin(7*t),1.0-.02*t+.05*cos(6*t));hem=(.02+.05*max(0,sin(8*t)),.02+.10*max(0,sin(6*t+2)))
  P=[]
  for s in(-1,1):
   L=[]
   for i in range(m+1):
    u=i/m;x=s*w[(s+1)//2]*(1-u)+rx*u;z=hem[(s+1)//2]*(1-u)+h*u;q=sin(pi*u)*(.10+.05*sin(5*t+s));L.append(V((x-s*q*.8,y+.035*sin(6*u+3*t)*(0<t<1),z-q*.55))+V((-s*.9,0,-.45))*off)
   P+=L if s<0 else L[::-1][1:]
  return P
 for q,o in((0,1),(1,-1)):
  if d==2 and q and 0:continue
  G=[[b.vt(p) for p in sect(j/n,q*.022)] for j in range(n+1)];w=2*m
  for j in range(n):
   for i in range(w):
    f=[G[j][i],G[j+1][i],G[j+1][i+1],G[j][i+1]];uv=[(.02+.96*a/n,.03+.94*abs(1-c/m)) for a,c in((j,i),(j+1,i),(j+1,i+1),(j,i+1))];b.fc(f if o<0 else f[::-1],'tentside',uv if o<0 else uv[::-1])
 b_=sect(1);v=lambda p,k=0:V(p)+V((0,k,0))
 # the back wall, hitched up over his legs
 bk=[v(p,.004) for p in b_];c=V((-.04,TY1+.004,.62))
 for q in(0,1):
  g=[b.vt(p-V((0,.02*q,0))) for p in bk];lo=[b.vt(p-V((0,.02*q,0))) for p in(V((.50,TY1,.50)),V((-.02,TY1+.05,.60)),V((-.55,TY1,.46)))]
  P=g+lo;b.fc(P if q else P[::-1],'tentdk',None);b.close(len(b.v)-len(P),len(b.f)-1,V((0,1 if not q else -1,0)))
 # two flaps, thrown open at the front
 fr=sect(0)
 if d<2:
  for s in(-1,1):
   L=fr[:m+1] if s<0 else fr[m:][::-1];R_=[]
   for i,p in enumerate(L):u=i/m;R_.append((p,p+V((s*(.05+.30*(1-u)**.7*(u>0 or 1)),-.06-.16*sin(pi*min(1,u+.25)),.02+.05*(1-u))) if i<m else p+V((0,-.03,.02))))
   for q in(0,1):
    a=[(b.vt(x+V((0,.018*q,0))),b.vt(y+V((0,.018*q,0)))) for x,y in R_];v0=len(b.v)-2*len(a);f0=len(b.f)
    for i in range(m):b.fc([a[i][0],a[i][1],a[i+1][1],a[i+1][0]],'tentdk',None)
    for k in range(f0,len(b.f)):b.close(v0,k,V((0,-1 if not q else 1,0))) if k==f0 else None
 # poles that cross over the ridge, one of them has had enough
 h=fr[m];N_=k_(d,6,4,3)
 for s in(-1,1):b.tube([(s*.98,TY0+.03,-.05),h+V((-s*.17,.02,.26))],.024 if d<2 else .03,'wood',N_)
 e=b_[m];b.tube([(e.x+.30,TY1-.16,0),(e.x+.20,TY1-.13,.5),(e.x-.02,TY1-.10,.98),(e.x-.16,TY1-.08,1.42)] if d<2 else [(e.x+.3,TY1-.15,0),(e.x-.16,TY1-.08,1.42)],.022 if d<2 else .03,'wood',N_,sm=2 if d==0 else 0)
 if d<2:
  # pegs and ropes. The pegs did not hold
  for p,g,t in((fr[0],(-1.30,TY0-.28,.03),(-30,20,0)),(fr[-1],(1.32,TY0-.22,.03),(35,-10,0)),(b_[0],(-1.22,TY1+.25,.04),(60,60,0)),(b_[-1],(1.20,TY1+.22,.03),(-20,-35,0))):
   b.tube([p,V(g)+Z*.07],.009,'rope',k_(d,4,3))
   if d==0:b.on(T(g,t));b.tube([(0,0,-.10),(0,0,.12)],.014,'steel',5);b.tube([(0,0,.12),(.045,0,.13),(.05,0,.09)],.012,'steel',4);b.M=b.stack.pop()
  # a patch, and a flag nobody asked for
  t0,t1=.42,.66;q=lambda t,u:(lambda S_:S_[-1].lerp(S_[m],u) if 0 else S_)(sect(t))
  L=[q(t0,0)[2*m-1 if m>2 else m+1],q(t1,0)[2*m-1 if m>2 else m+1],q(t1,0)[m+m//2],q(t0,0)[m+m//2]]
  if d==0:nn=(L[1]-L[0]).cross(L[3]-L[0]).normalized();nn=nn if nn.x>0 else -nn;v0,f0=len(b.v),len(b.f);b.fc([b.vt(p+nn*.022) for p in L],'patchB',[(0,0),(1,0),(1,1),(0,1)]);b.close(v0,f0,nn)
 tp=V((e.x-.16,TY1-.08,1.42));b.tube([tp,tp+V((.0,.0,.03))],.03,'cup',N_) if d<2 else None
 o=b.make('hitchhiker-tent_LOD%d'%d,None,sharp=45);return o
