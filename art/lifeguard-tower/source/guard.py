"""The lifeguards: sea lions in red shorts. guard(kind) adds one to the mesh, standing, facing -Y, feet on the ground.
Kinds: 'guard' 2.2 m, 'muscle' 3 m, 'hunk' 7.6 m. Each has the same bones, so one set of moves fits all. Runs inside build.py and rig.py."""
GK=dict(guard=dict(h=1.,chest=1.10,waist=1.04,arm=1.10,leg=1.12,sh=1.,head=1.30,neck=1.28),
 muscle=dict(h=1.33,chest=1.42,waist=.92,arm=1.75,leg=1.18,sh=1.50,head=1.0,neck=1.45),
 hunk=dict(h=3.40,chest=1.52,waist=.95,arm=1.92,leg=1.30,sh=1.62,head=.84,neck=1.5))
def bones(kind):
 "joint positions in metres"
 k=GK[kind];s=k['sh'];h=k['h'];B={}
 J=dict(root=(0,0,0),hips=(0,.06,.80),spine=(0,.05,1.04),chest=(0,.01,1.32),neck=(0,-.02,1.62),head=(0,-.05,1.86),jaw=(0,-.18,1.83),tail=(0,.24,.74))
 for d,n in((1,'.L'),(-1,'.R')):
  J['upperarm'+n]=(d*.285*s,.0,1.47);J['forearm'+n]=(d*(.285*s+.24*k['arm']**.3),.01,1.18);J['flipper'+n]=(d*(.285*s+.33*k['arm']**.3),-.05,.90)
  J['thigh'+n]=(d*.155,.04,.76);J['shin'+n]=(d*.19,-.03,.45);J['foot'+n]=(d*.19,.06,.13);J['whisker'+n]=(d*.10,-.44,1.845)
 return {n:V(p)*h for n,p in J.items()}
PARENT=dict(hips='root',spine='hips',chest='spine',neck='chest',head='neck',jaw='head',tail='hips');[PARENT.update({'upperarm'+n:'chest','forearm'+n:'upperarm'+n,'flipper'+n:'forearm'+n,'thigh'+n:'hips','shin'+n:'thigh'+n,'foot'+n:'shin'+n,'whisker'+n:'head'}) for n in('.L','.R')]
TAGS=[]
def paddle(a,d,side,L,W,T,m,toes=5,curl=0.,n=20):
 "a flipper: one broad flat blade with a scalloped end"
 a,d,side=V(a),V(d).normalized(),V(side).normalized();up=d.cross(side);rows=[]
 for t,w,h in((-.10,.40,1.25),(.10,.62,1.3),(.35,.92,1.05),(.60,1.06,.85),(.80,1.05,.62),(.94,.90,.40),(1.,.62,.12)):
  r=[]
  for i in range(n):q=tau*i/n;x=cos(q);sc=(.10*abs(cos(x*pi*toes/2))-.16*x*x)*max(0,(t-.45)/.55);r.append(a+d*L*(t+sc)+side*W*w*x+up*(T*h*sin(q)*(1-.35*abs(cos(x*pi*toes/2))*(t>.5))+curl*L*t*t))
  rows.append(r)
 join(rows,m,n)
class tag:                                                     # vertices made inside belong to one bone
 def __init__(s,b):s.b=b
 def __enter__(s):s.i=len(G.vs)
 def __exit__(s,*a):TAGS.append((s.i,len(G.vs),s.b))
def guard(kind='guard',cap=False,flt=True,fine=1.):
 k=GK[kind];J=bones(kind);h=k['h'];TAGS.clear();i0=len(G.vs);v=lambda x,y,z:V((x,y,z))*h;P_=lambda n:J[n];c,w,a,l,n_=k['chest'],k['waist'],k['arm'],k['leg'],k['neck'];vx=.058*h/fine;S=[]
 R=lambda x,y,z:(x*h,y*h,z*h)
 # one sleek body: belly, big chest, long neck
 S=[(v(0,.05,.86),R(.27*w+.02,.25*w,.20)),(v(0,-.02,1.06),R(.285*w,.27*w,.24)),(v(0,-.01,1.36),R(.31*c,.255*c**.6,.25)),(v(0,.0,1.50),v(0,-.03,1.74),.205*h*n_,.155*h*n_**.7)]
 if kind!='guard':
  for d in(1,-1):S+=[(v(d*.155*c,-.17*c**.55,1.40),R(.165*c,.11*c,.135)),(v(d*.20*c,.05,1.56),R(.16*c,.14*c,.10))]      # chest and shoulders like armour
  for d in(1,-1):
   for q in range(3):S.append((v(d*.075,-.235*w-.02,1.20-.10*q),R(.07,.05,.045)))
 for d,n in((1,'.L'),(-1,'.R')):
  A,E,H_=J['upperarm'+n],J['forearm'+n],J['flipper'+n];S+=[(A+V((-d*.05*h,0,0)),A.lerp(E,.5),.115*h*a,.098*h*a),(A.lerp(E,.4),E,.10*h*a,.078*h*a**.8),(E,H_,.080*h*a**.85,.062*h*a**.55)]
  if kind!='guard':S.append((A.lerp(E,.55)+V((d*.03,-.05,0))*h,(.115*h*a**.85,.12*h*a**.85,.13*h)))
  T_,K_,F_=J['thigh'+n],J['shin'+n],J['foot'+n];S+=[(T_,K_,.135*h*l,.098*h*l),(K_,F_+V((0,0,.02*h)),.095*h*l,.062*h*l)]
 S+=[(J['tail'],J['tail']+v(0,.17,-.10),.075*h,.03*h)]
 soft(S,slate,vx,4);oval(v(0,0,1.27),F,.185*h*(c+w)/2,.30*h,belly,(.008 if kind=='guard' else .030)*h,18,4,pinch=.15)
 # flippers with fingers and nails
 for d,n in((1,'.L'),(-1,'.R')):
  E,H_=J['forearm'+n],J['flipper'+n];q=(H_-E).normalized();fw=V((0,-1,0));fw=(fw-q*fw.dot(q)).normalized();t_=q.cross(fw).normalized();sz=h*a**.42*1.12
  with tag('flipper'+n):
   paddle(H_-q*.10*sz,q,t_,.46*sz,.125*sz,.040*sz,slate,5,curl=.05)
   for j in range(4):x=(j-1.5)*.052;ball(H_+q*(.275-.05*abs(j-1.5))*sz+t_*x*sz+fw*.030*sz,(.012*sz,.010*sz,.015*sz),rub,5,3)
 # feet: hind flippers, flat and wide like a diver's fins
  F_=J['foot'+n]
  with tag('foot'+n):
   paddle(F_+v(0,.07,-.055),V((d*.10,-1,-.06)),X,.50*h,.15*h*l**.5,.055*h,slate,3)
 # red shorts
 nn=22;hz=.80
 with tag('hips'):
  rows=[]
  for z,rx,ry in((.665,.12,.13),(.70,.24,.225),(.76,.295,.272),(.84,.305,.288),(.92,.300,.288),(.975,.292,.28),(.985,.268,.255)):rows.append([v((rx*w+.012)*cos(tau*i/nn),(ry*w+.012)*sin(tau*i/nn)+.05,z) for i in range(nn)])
  join(rows,shorts,nn,cap=False)
  rows=[[v((.300*w+.022)*cos(tau*i/nn),(.287*w+.022)*sin(tau*i/nn)+.05,z) for i in range(nn)] for z in(.935,.995)];join(rows,cream,nn,cap=False)
 for d,n in((1,'.L'),(-1,'.R')):
  T_,K_=J['thigh'+n],J['shin'+n]
  with tag('thigh'+n):
   q=(K_-T_);pipe([T_+v(d*.0,0,.06),T_.lerp(K_,.25),T_.lerp(K_,.62)],[.148*h*l,.166*h*l,.172*h*l],shorts,14);e=T_.lerp(K_,.62);ring(e,q,.163*h*l,.018*h,cream,14,5)
 # head: short wide snout, big calm eyes, tiny ears
 H_=J['head'];hs=h*k['head'];g=lambda x,y,z:H_+V((x,y,z))*hs*1.12
 with tag('head'):
  soft([(g(0,.0,.06),(.185*hs*1.12,.205*hs*1.12,.170*hs*1.12)),(g(0,-.12,.0),g(0,-.25,-.015),.132*hs*1.12,.112*hs*1.12),(g(.055,-.33,-.025),.07*hs*1.12),(g(-.055,-.33,-.025),.07*hs*1.12),(J['neck'].lerp(H_,.55),H_,.150*h*n_**.6,.155*hs*1.12)],slate,.050*hs/fine,3)
  ball(g(0,-.385,.032),(.058*hs,.034*hs,.040*hs),rub,10,6)
  for d in(1,-1):
   e=g(d*.092,-.128,.115);ball(e,(.066*hs,.058*hs,.075*hs),white,12,8);ball(e+V((-d*.006,-.040,.0))*hs,(.044*hs,.028*hs,.053*hs),rub,10,6);ball(e+V((-d*.006-.013,-.066,.022))*hs,(.012*hs,.008*hs,.013*hs),white,6,4)
   shell(e,(.075*hs,.068*hs,.084*hs),slate,22 if kind=='guard' else 12,88,12,4,(X,(Y*.97+Z*.24).normalized(),(Z*.97-Y*.24).normalized()),.008*hs)
   pipe([e+V((d*x,-.045+abs(x)*.25,z))*hs for x,z in((-.060,.060),(-.01,.088),(.050,.086),(.088,.058))],[.012*hs,.019*hs,.017*hs,.006*hs],navy,6)
   pipe([g(d*.165,.03,.10),g(d*.205,.055,.075),g(d*.222,.075,.03)],[.028*hs,.024*hs,.006*hs],slate,6)
   for a_,b_ in((0,0),(.03,.022),(-.01,.035)):ball(g(d*(.095+a_),-.365+a_*1.4,-.01-b_),.0085*hs,navy,4,3)
  pipe([g(x,-.345+abs(x)*.55,-.072+abs(x)*.42) for x in(-.13,-.08,-.03,0,.03,.08,.13)],[.004*hs,.011*hs,.012*hs,.011*hs,.012*hs,.011*hs,.004*hs],mouth,5)
 with tag('jaw'):soft([(g(0,-.14,-.075),g(0,-.265,-.085),.085*hs,.068*hs)],slate,.05*hs/fine,2)
 # whiskers, long enough for slow motion
 for d,n in((1,'.L'),(-1,'.R')):
  with tag('whisker'+n):
   for j in range(4):b=g(d*(.09+.012*(j%2)),-.36+.018*j,-.012-.02*j);L=.40-.035*j;pipe([b,b+V((d*.45,-.05,-.02-.05*j))*L*hs,b+V((d*.85,.12,-.10-.12*j))*L*hs,b+V((d*1.08,.36,-.10-.20*j))*L*hs],[.0085*hs,.0085*hs,.006*hs,.0025*hs],cream,4)
 # whistle on a cord
 with tag('chest'):
  y0=-(.255*c**.6+(.05*c if kind!='guard' else .012));pipe(catmull([v(d*x,y,z) for d,x,y,z in((1,.15*n_,.02,1.62),(1,.13*c,-.17*c**.6,1.52),(1,.0,y0-.03,1.33),(-1,.13*c,-.17*c**.6,1.52),(-1,.15*n_,.02,1.62))],3),.010*h,cream,5)
  p=v(0,y0-.045,1.30);rod(p-X*.03*h,p+X*.03*h,.036*h,red if kind!='hunk' else gold,10);box(p+v(.0,-.03,.02),(.035*h,.07*h,.028*h),red if kind!='hunk' else gold,.004*h)
 if cap:
  with tag('head'):
   e=g(0,.0,.085);r=.205*hs*1.12;shell(e,(r,r*1.07,r*.98),yellow,14,89,16,6,thick=.01*hs)
   for ring_,(el,m) in enumerate(((24,9),(48,7),(70,4),(90,1))):
    for j in range(m):A_=tau*(j+.5*(ring_%2))/m;q=V((cos(A_)*cos(radians(el)),sin(A_)*cos(radians(el)),sin(radians(el))));p=e+q*r;lat(p,q,[(-.01*hs,.026*hs),(.045*hs,.016*hs),(.085*hs,.002*hs)],yellow,6,False)
 if flt:                                                       # a red rescue float under the right arm
  with tag('chest' if kind=='guard' else 'chest'):
   p=J['upperarm.R']+v(-.03,.17,-.30);q=V((.10,.25,1)).normalized();lat(p-q*.42*h,q,[(0,.03*h),(.06*h,.075*h),(.70*h,.075*h),(.78*h,.03*h)],red,10);[ring(p+q*z*h,q,.075*h,.010*h,cream,10,4) for z in(-.26,.20)];pipe(catmull([p+q*.40*h,v(-.16*c,.10,1.62),v(.05,.17*c**.5,1.50),v(.26*c,.05,1.25)],3),.012*h,cream,4)
 return i0
