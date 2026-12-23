# Storm grid: the static cat and the ants with their light. A cat and a light can only end in one thing: the laser pointer.
# The ants aim it, and a thundercloud in the shape of the cat, as big as a bus, hunts the red dot over the crowd. The lightning wool she drags along ties all towers together
ATLAS='Super3'
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/pinball.py',encoding='utf8').read())
at=lambda c,M,o=V((0,0,0)):Matrix.Translation(V(c)+V(o))@M@Matrix.Translation(-V(c))
R3=lambda e:rot('Z',e[2])@rot('Y',e[1])@rot('X',e[0])
def hold(x):return max(.002,x)
def only(o,keep,drop=lambda c:False):
 # keeps the faces that hang on certain bones
 gn=[g.name for g in o.vertex_groups];ok=[(gn[max(v.groups,key=lambda a:a.weight).group] if len(v.groups) else '') in keep and not drop(v.co) for v in o.data.vertices];bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if not ok[v.index]],context='VERTS');bm.to_mesh(o.data);bm.free()
def adopt(o,rig,ren):
 # hangs a borrowed mesh on my skeleton. ren: old bone name -> new one
 for v in list(o.vertex_groups):
  n=ren(v.name)
  if n in rig.data.bones:v.name=n
  else:o.vertex_groups.remove(v)
 o.parent=rig;m=o.modifiers.new('Rig','ARMATURE');m.object=rig;return o
def reach(S,E,H0,S1,H,pole):
 # two bones to a point: rest shoulder, elbow, hand, then the shoulder and hand of today
 a,c=(E-S).length,(H0-E).length;v=H-S1;L=min(v.length,(a+c)*.998);v=v.normalized();x=(a*a-c*c+L*L)/(2*L);h=sqrt(max(0,a*a-x*x));p=V(pole);p=(p-v*p.dot(v)).normalized();E1=S1+v*x+p*h;H1=S1+v*L
 return Matrix.Translation(S1)@(E-S).rotation_difference(E1-S1).to_matrix().to_4x4()@Matrix.Translation(-S),Matrix.Translation(E1)@(H0-E).rotation_difference(H1-E1).to_matrix().to_4x4()@Matrix.Translation(-E)
HD_=V((0,-.10,.585));K=8.6                     # the head of the cat on the car, and how much bigger the storm wears it
HC=V((0,-2.75,4.55));HM=Matrix.Translation(HC)@Matrix.Scale(K,4)@Matrix.Translation(-HD_)
LEG={'FL':(V((1.0,-1.35,2.95)),V((1.18,-1.15,1.75)),V((1.02,-1.75,.62))),'FR':None,'BL':(V((1.05,2.35,2.75)),V((1.30,1.75,1.65)),V((1.15,2.45,.58))),'BR':None}
for a_,c_ in(('FR','FL'),('BR','BL')):LEG[a_]=tuple(V((-p.x,p.y,p.z)) for p in LEG[c_])
TL=[V((0,3.45,3.35)),V((0,4.75,4.55)),V((0,4.05,5.45)),V((0,5.55,6.75)),V((0,5.15,8.75))]
def storm():
 """The thundercloud cat, 6 m long. The origin is on the ground under her chest, she looks towards -Y"""
 root=empty('StormCat');rb=borrow_rig('last-weapons','lightning-link.blend','Cat_Rig');HB=('head','ears','lids','brows','jaw','whisk')
 bn={'root':((0,0,0),None),'hips':((0,2.3,3.0),'root'),'chest':((0,-.9,3.1),'root'),**{n:(tuple(HM@rb[n][0]),'chest' if n=='head' else 'head') for n in HB},'rain':((0,.6,2.4),'root')}
 for n,(s,e,h) in LEG.items():bn[n+'1']=(tuple(s),'chest' if n[0]=='F' else 'hips');bn[n+'2']=(tuple(e),n+'1')
 for i in range(4):bn['tail%d'%(i+1)]=(tuple(TL[i]),'tail%d'%i if i else 'hips')
 rig=armature('StormCat_Rig',bone_table(bn),root);b=B();q=random.Random(12)
 sky=lambda u,v:((u*2)%1 if u<1 else 1,.10+.86*v)
 def puff(c,r,n=11,l=7,sw='cloud'):b.ball(c,(r*q.uniform(.95,1.12),r*q.uniform(.95,1.12),r*q.uniform(.86,.98)),sw,n,l,uv=sky if sw=='cloud' else None,phase=q.random()*6,rot=(q.uniform(-14,14),q.uniform(-14,14),0))
 # a body of cloud: big puffs along the back, small ones that spill out at the sides
 for y,r,z in((2.55,1.25,3.0),(1.35,1.32,3.15),(.10,1.30,3.2),(-1.05,1.38,3.25)):
  u=max(0,min(1,(2.3-y)/3.2));b.bone={'hips':1-u,'chest':u} if .02<u<.98 else ('hips' if u<.5 else 'chest');puff((0,y,z),r,15,9)
  for k in range(7):
   a=radians(-32+k*(244/6));e=r*.80;puff((e*cos(a)*1.02,y+q.uniform(-.45,.45),z+e*sin(a)*.86),r*q.uniform(.36,.54),sw='storm' if sin(a)<.05 else 'cloud')
  for x in(-.5,.5):puff((x,y+q.uniform(-.2,.2),z-r*.62),r*.50,sw='stormdk')
 b.bone='hips'
 for k in range(5):a=radians(-10+k*50);puff((1.0*cos(a),3.30,3.0+.80*sin(a)),q.uniform(.44,.60))
 # mane round the borrowed face
 b.bone='head'
 for k in range(11):a=radians(-38+k*25.6);puff((1.62*cos(a),-2.15+q.uniform(-.1,.2),4.35+1.38*sin(a)),q.uniform(.50,.68))
 puff((0,-1.75,4.55),1.42,14,8)
 for n,(s,e,h) in LEG.items():
  b.bone=n+'1';puff(s.lerp(e,.05),.74,12,7);puff(s.lerp(e,.65),.58);b.bone=n+'2';puff(e.lerp(h,.25),.50);puff(e.lerp(h,.72),.44,sw='storm');x=h+V((0,-.20,-.18));b.ball(x,(.60,.74,.42),'stormlt',14,8)
  for k in(-1,0,1):b.ball(x+V((.26*k,-.58,-.08)),(.20,.22,.20),'stormlt',8,5)
 # the bolt she was born with
 b.mat='glow'
 for i in range(4):
  b.bone='tail%d'%(i+1);p,o=TL[i],TL[i+1];d=(o-p).normalized();w=(.42,.36,.30,.22)[i];b.tube([p-d*.10,o+d*(.10 if i<3 else 0)],[(w*.55,w),(w*.50,w*.86)] if i<3 else [(w*.55,w*1.2),(.01,.01)],'glowgold',4,up=X,cap=True)
 b.bone='rain'
 for x,y in((.7,1.6),(-.8,.4)):Pz=[(x,y,2.1),(x+.22,y-.25,1.65),(x-.12,y-.1,1.55),(x+.16,y-.35,.95)];b.tube(Pz,[(.05,.15),(.045,.13),(.045,.13),(.005,.005)],'glowgold',4)
 b.mat='paint'
 for i in range(14):b.ball((q.uniform(-1.15,1.15),q.uniform(-1.4,2.8),q.uniform(.5,1.9)),(.075,.075,.20),'tears',6,4)
 # pupils as big as plates: she has seen the dot
 b.bone='head'
 for s in(-1,1):c=HM@V((s*.072,-.219,.622));b.eye(c,(.60,.59),(s*.20,-1,.02),look=(-s*.05,-.10),art='eye',n=20,flat=.60,rim='stormdk');b.disc(c+V((s*.20,-1,-.10)).normalized()*.395,(s*.20,-1,-.10),.27,'ink',14,bulge=.015);b.ball(c+V((s*.05-.13,-.41,.16)),(.095,.04,.11),'white',8,5)
 fr=borrow('last-weapons','lightning-link.blend',['Cat_Mesh'],'W6')['Cat_Mesh'];only(fr,HB);fr.data.transform(HM);o=b.make('cloud',rig=rig,sharp=80);adopt(fr,rig,lambda n:n if n in HB else 'x');join([o,fr],'StormCat_Mesh');C=lambda n:V(bn[n][0])
 def cat(ch=(V((0,0,0)),(0,0,0)),hi=(V((0,0,0)),(0,0,0)),hd=(0,0,0),paws=None,tail=(0,0),lid=0,ear=0,brow=0,rain=1,sq=1,whisk=0,root_=I4):
  """ch, hi: how far chest and hips have moved and turned. paws: where each paw is now, in the space of the root"""
  D={'root':I4};S_=scl(1/sqrt(sq),1/sqrt(sq),sq);D['chest']=at(C('chest'),R3(ch[1])@S_,ch[0]);D['hips']=at(C('hips'),R3(hi[1])@S_,hi[0]);HE=D['chest']@at(HM@V((0,-.03,.50)),R3(hd));D['head']=HE;D['jaw']=HE;D['ears']=HE@at(C('ears'),rot('X',ear));D['lids']=HE@at(C('lids'),rot('X',lid));D['brows']=HE@Matrix.Translation(Z*brow);D['whisk']=HE@at(C('whisk'),rot('X',whisk))
  for n,(s,e,h) in LEG.items():
   P=D['chest' if n[0]=='F' else 'hips'];D[n+'1'],D[n+'2']=reach(s,e,h,P@s,(paws or {}).get(n,h),(.35 if n[1]=='L' else -.35,1 if n[0]=='F' else -1,0))
  for i in range(4):D['tail%d'%(i+1)]=(D['tail%d'%i] if i else D['hips'])@at(TL[i],rot('X',tail[0]*(1 if i%2 else -.6))@rot('Y',tail[1]*(.6+.3*i)))
  D['rain']=at((0,.6,2.4),scl(1,1,hold(rain)))
  return {n:root_@M for n,M in D.items()}
 def feet(o={},**k):return {n:LEG[n][2]+V(k.get(n,(0,0,0))) for n in LEG}
 def pounce(f):
  # bottom up, wiggle, wiggle, wiggle, and off she goes on frame 18. Both paws hit the dot on frame 27, which lies at the origin. Then: where is it?
  t=f-1;go=smoothstep(16,26,t);y=13.0*(1-go)+1.95;air=4.6*4*go*(1-go);w=sin(t*1.75)*smoothstep(2,5,t)*(1-smoothstep(14,17,t));cr=smoothstep(0,5,t)*(1-smoothstep(15,18,t));st=smoothstep(16,19,t)*(1-smoothstep(24,27,t));la=max(0,1-abs(t-27.5)/4);pat=smoothstep(30,33,t)*(1-smoothstep(42,46,t));a=(t-31)*.95
  p=feet(FL=(0,-2.0*st+(-.2 if t>26 else 0)*0,1.9*st+pat*.85*max(0,sin(a))),FR=(0,-2.0*st,1.9*st+pat*.85*max(0,-sin(a))),BL=(0,1.8*st,1.2*st),BR=(0,1.8*st,1.2*st))
  pt=keys(t,[(15,0),(18,24),(22,4),(26,-16),(31,0)]);return cat((V((0,0,-1.05*cr-.85*la)),(pt+8*cr+5*la,0,0)),(V((.40*w,0,.10*cr-.30*la)),(pt,7*w,9*w)),(-14*cr-pt*.7+10*la+13*pat,9*pat*sin(a*.5),10*pat*sin(a)),p,(12*st+7*sin(t*.7),16*w+8*sin(t*.5)),-16*pat*(sin(a)>.4),-26*cr-18*st+6*pat,.10*cr+.22*la,.6+.4*sin(t*2.1),1-.16*la+.12*st,10*cr,Matrix.Translation((0,y,air)))
 def chase(f):
  a=tau*(f-1)/16;r=lambda ph,x:(0,-1.35*cos(a+ph),.95*max(0,sin(a+ph)))
  return cat((V((0,0,.28*sin(a+.6))),(7*sin(a),0,0)),(V((0,0,.32*sin(a+2.6))),(-9*sin(a+.4),0,0)),(-6*sin(a+.4)+6,0,0),feet(FL=r(0,1),FR=r(.55,1),BL=r(pi,1),BR=r(pi+.55,1)),(9*sin(a),6*sin(a)),0,-14+6*sin(a),.08,.7+.3*sin(2*a),1+.05*sin(2*a),6*sin(a))
 def appear(f):
  # a small cloud that was having a quiet day
  t=f-1;k=keys(t,[(0,.03),(8,.45),(11,.40),(18,1.12),(22,.96),(25,1)]);return cat(hd=(-10*sin(t*.5)*(t<22),0,0),tail=(0,20*sin(t*.8)*(t<24)),lid=-20*(t<9),rain=smoothstep(16,24,t),sq=1+.22*sin(t*.9)*(1-t/25),root_=Matrix.Translation(Z*2.2*(1-min(1,k)))@Matrix.Scale(hold(k),4))
 def vanish(f):
  # she has rained herself empty
  t=f-1;u=smoothstep(3,22,t);k=keys(t,[(0,1),(18,.42),(24,.002)]);return cat((V((0,0,-.5*u)),(4*u,0,0)),(V((0,0,-.4*u)),(0,0,0)),(18*u,4*sin(t*1.5),0),None,(0,-10*u),10*u,24*u,-.05*u,1.0+.9*sin(pi*min(1,t/20)),1-.25*u,-14*u,Matrix.Translation(Z*2.4*(1-k))@Matrix.Scale(hold(k),4))
 for n,l,fn in(('Storm_Pounce',47,pounce),('Storm_Chase',17,chase),('Storm_Appear',26,appear),('Storm_Vanish',25,vanish)):clip(rig,n,l,lambda f,fn=fn:move(rig,fn(f)),1)
 rest(rig);return root
def wool():
 """Lightning wool: three shapes of 8 m along -Y that take turns, and the ball it comes from"""
 out=[];q=random.Random(5);root=empty('Wool');ob=[]
 for j in range(3):
  b=B();b.mat='glow';n=9;P_=[V((0,0,0))]+[V((q.uniform(-.42,.42),-i,q.uniform(-.42,.42))) for i in range(1,8)]+[V((0,-8,0))]
  for k,(sw,r) in enumerate((('halo',.115),('glowteal',.10))):
   Q=[]
   for i in range(17):
    p=P_[i//2] if i%2==0 else P_[i//2].lerp(P_[i//2+1],.5);a=i*1.35+k*pi+j;w=.13*(0 if i in(0,16) else 1);Q.append(p+V((w*cos(a),0,w*sin(a))))
   b.tube(Q,r,sw,4,cap=False)
  for i in(2,5):p=P_[i];d=V((q.uniform(-1,1),-.4,q.uniform(-1,1))).normalized();b.tube([p,p+d*.45+V((.1,0,-.1)),p+d*.95],[.05,.04,.004],'halo',4)
  ob.append(b.make('Wool_%s'%'ABC'[j],root))
 def crackle(f):
  for i,o in enumerate(ob):v=((f-1)//2)%3==i;o.scale=(1,1,1) if v else (.001,)*3;o.location=(0,0,0)
 clip(ob,'Wool_Crackle',7,crackle,1);return root
def ball():
 root=empty('WoolBall');b=B();b.bone=None;b.mat='glow';b.ball((0,0,0),1.36,'glowteal',18,10)
 for k in range(9):
  M=T((0,0,0),(37*k,61*k,23*k))
  for h in(-.22,0,.22):r=sqrt(1.44**2-h*h);b.tube([M@V((r*cos(tau*i/18),r*sin(tau*i/18),h)) for i in range(18)],.085,('halo','glowteal','glowwhite')[k%3],4,closed=True)
 o=b.make('WoolBall_Mesh',root,sharp=70);clip([o],'WoolBall_Roll',25,lambda f:setattr(o,'rotation_euler',(radians(360*(f-1)/24),0,0)),1);return root
def dot():
 """The red dot, 4 m across, and one metre of beam along -Y"""
 root=empty('RedDot');b=B();b.bone=None;b.mat='glow';b.lathe([(0,.10),(1.25,.10),(1.42,.05),(1.42,0)],'glowred',28);b.lathe([(1.72,.0),(1.72,.07),(2.0,.07),(2.0,.0)],'glowcor',32,cap=False)
 for k in range(4):a=tau*k/4+pi/4;d=V((cos(a),sin(a),0));b.box((.60,.13,.07),'glowcor',0,Matrix.Translation(d*2.25+Z*.035)@rot('Z',degrees(a)),1)
 o=b.make('RedDot_Mesh',root,sharp=40)
 def jit(f):a=tau*(f-1)/12;k=1+.10*sin(2*a);o.location=(.22*sin(a),.16*sin(2*a+.6),0);o.scale=(k,k,1);o.rotation_euler=(0,0,radians(90*(f-1)/12))
 clip([o],'Dot_Jitter',13,jit,1);r2=empty('LaserLine');b=B();b.bone=None;b.mat='glow';b.tube([(0,0,0),(0,-1,0)],.085,'glowred',8,cap=False);b.tube([(0,0,0),(0,-1,0)],.035,'glowwhite',6);b.make('Laser_Line',r2);r2.parent=root;r2.location=(4,0,1);return root
# ------------------------------------------------------------------ car part: two ants, one pointer, one cat who can't look away
AS=.50;AP={'al_':Matrix.Translation((.285,-.215,.035))@rot('Z',10)@Matrix.Scale(AS,4)@Matrix.Translation((0,-.10,0)),'ar_':Matrix.Translation((-.285,-.215,.035))@rot('Z',-10)@Matrix.Scale(AS,4)@Matrix.Translation((0,-.10,0))}
def post():
 root=empty('LaserCat');cb=borrow_rig('last-weapons','lightning-link.blend','Cat_Rig');ab=borrow_rig('more-weapons','laser-headlights.blend','Ant_L_Rig');CM_=Matrix.Translation((0,.115,.030))
 KC=[n for n in cb if not n.startswith('ball') and n!='root'];KA=[n for n in ab if n not in('glass',)];LP=V((0,-.335,.375))
 bn={'root':((0,0,0),None),**{'cat_'+n:(tuple(CM_@cb[n][0]),'cat_'+cb[n][1] if cb[n][1] in KC else 'root') for n in KC},'laser':(tuple(LP),'root'),'flash':(tuple(LP+V((0,-.20,0))),'laser')}
 for pre,M in AP.items():
  for n in KA:bn[pre+n]=(tuple(M@ab[n][0]),pre+ab[n][1] if ab[n][1] in KA else 'root')
 rig=armature('LaserCat_Rig',bone_table(bn),root);b=B();b.bone='root'
 b.box((.80,.86,.030),'navy',.012,T((0,-.035,.015)));[b.ball((x,y,.031),.016,'gold',6,3) for x in(-.36,.36) for y in(-.42,.35)]
 # two crates to stand on, instead of the headlights
 for s in(-1,1):
  b.box((.215,.185,.112),'wood',.008,T((s*.285,-.240,.086),(0,0,s*10)),1);[b.box((.223,.193,.016),'brown',.003,T((s*.285,-.240,z_),(0,0,s*10)),1) for z_ in(.050,.122)]
 # tripod of an army that has waited a hundred years
 for a in(90,210,330):d=V((cos(radians(a)),sin(radians(a)),0));b.tube([LP+V((0,0,-.045)),LP+d*.115+Z*(-LP.z+.035)],[.011,.009],'brass',6);b.ball(LP+d*.115+Z*(-LP.z+.036),.014,'ink',6,4)
 b.ball(LP+V((0,0,-.045)),.022,'ink',8,5);b.bone='laser';M=aim(LP,(0,-1,0))
 b.lathe([(0,-.205),(.026,-.205),(.032,-.195),(.034,-.10),(.034,.12),(.040,.128),(.040,.180),(.030,.196),(.018,.200)],['chrome','chrome','red','red','chrome','gold','gold','ink'],16,M);b.box((.020,.050,.016),'gold',.004,T(LP+V((0,.055,.036))),1);b.lathe([(.014,0),(.014,.010),(0,.013)],'lime',10,T(LP+V((0,-.02,.034))));b.mat='glow';b.disc(LP+V((0,-.201,0)),(0,-1,0),.019,'glowred',10,bulge=.004)
 b.bone='flash';b.prism(star(.075,.36,8),.008,'glowred','glowcor',.0,FRONT(LP+V((0,-.225,0))));b.mat='paint'
 # pupils like plates here too
 b.bone='cat_head'
 for s in(-1,1):c=CM_@V((s*.072,-.219,.622));b.disc(c+V((s*.20,-1,-.06)).normalized()*.034,(s*.20,-1,-.06),.036,'ink',14,bulge=.004);b.ball(c+V((s*.006-.013,-.040,.016)),(.010,.005,.012),'white',7,4)
 parts=[b.make('post',rig=rig,sharp=50)];ct=borrow('last-weapons','lightning-link.blend',['Cat_Mesh'],'W6')['Cat_Mesh'];ct.data.transform(CM_);parts.append(adopt(ct,rig,lambda n:'cat_'+n if n!='root' else 'root'))
 for pre,src in(('al_','Ant_L_Mesh'),('ar_','Ant_R_Mesh')):an=borrow('more-weapons','laser-headlights.blend',[src],'W5')[src];only(an,KA,lambda c:abs(c.y-.05)<.034 and c.x*c.x+c.z*c.z<.250**2);an.data.transform(AP[pre]);parts.append(adopt(an,rig,lambda n,pre=pre:pre+n))
 join(parts,'LaserCat_Mesh');C=lambda n:V(bn[n][0]);TI=[n for n in KC if n.startswith('tail')];TI.sort()
 def pose_(ya=0,pi_=0,fl=0,bd=(0,0,0),bz=0,sq=1,fluff=1,hd=(0,0,0),ear=0,wh=0,tail=0,yaw_=0,ants=((0,0,0,0),(0,0,0,0)),lid=0,brow=0,kick=0):
  D={'root':I4};L=at(LP,rot('Z',ya)@rot('X',pi_),V((0,kick,0)));D['laser']=L;D['flash']=L@at(C('flash'),Matrix.Scale(hold(fl),4)@rot('Y',fl*70));B_=at(C('cat_body'),R3(bd)@scl(1/sqrt(sq),1/sqrt(sq),sq),Z*bz);D['cat_body']=B_;D['cat_fluff']=B_@at(C('cat_fluff'),Matrix.Scale(fluff,4))
  H=B_@at(CM_@V((0,-.03,.46)),R3(hd));D['cat_head']=H;D['cat_jaw']=H;D['cat_ears']=H@at(C('cat_ears'),rot('X',ear));D['cat_lids']=H@at(C('cat_lids'),rot('X',lid));D['cat_brows']=H@Matrix.Translation(Z*brow);D['cat_whisk']=H@at(C('cat_whisk'),rot('X',wh));p=B_
  for i,n in enumerate(TI):p=p@at(C('cat_'+n),rot('X',tail*(1 if i%2 else -.7))@rot('Y',yaw_*(.5+.4*i)));D['cat_'+n]=p
  for pre,(z,lean,arm,nod) in zip(('al_','ar_'),ants):
   s=1 if pre=='al_' else -1;g=lambda n:C(pre+n);BO=at(g('body'),rot('X',lean),Z*z);D[pre+'root']=Matrix.Translation(Z*z*.4) if pre+'root' in bn else I4;D[pre+'body']=BO;D[pre+'bum']=BO@at(g('bum'),rot('X',-lean*1.4));HE=BO@at(g('head'),rot('X',nod)@rot('Z',s*26));D[pre+'head']=HE
   for q_ in 'LR':D[pre+'ant.'+q_]=HE@at(g('ant.'+q_),rot('X',nod*1.5));D[pre+'arm.'+q_]=BO@at(g('arm.'+q_),rot('Z',-s*30)@rot('X',-arm*(1 if q_==('R' if s>0 else 'L') else .25)))
  return {n:M for n,M in D.items() if n in bn}
 def aim_(f):
  # the ants lead the light slowly to and fro. Her head hangs on it as if on a string, her bottom gets ready
  t=f-1;a=tau*t/48;y=17*sin(a);w=sin(a*8)*max(0,sin(a*2-.3))
  return pose_(y,4*sin(2*a),.10+.04*sin(a*6),(2*sin(2*a),3.2*w,.8*y*.2+4*w),.004*abs(w),1+.02*sin(2*a),1+.03*sin(a*6),(5+3*sin(2*a),4*sin(a),1.15*y),-14+5*sin(a*4),6*sin(a*4),6*sin(2*a),16*sin(a*2),((.006*abs(sin(a*4)),6+3*sin(a*2),22,-6*sin(a*2)),(.006*abs(cos(a*4)),5+3*sin(a*2+1),16,6*sin(a*2))),0,.008+.006*sin(a*2))
 def zap(f):
  t=f-1;a=tau*t/12;p=max(0,cos(a));return pose_(13*sin(a),-3+5*cos(a),.55+.45*cos(2*a),(-5*p,5*sin(a),6*sin(a)),.030*p,1+.10*cos(a),1.10+.09*sin(a*3),(9*cos(a),7*sin(a),16*sin(a)),-20+8*cos(a),14*sin(a*2),12*cos(a),22*sin(a),((.045*p,8*cos(a),50+22*cos(a),-12*cos(a)),(.045*max(0,-cos(a)),-8*cos(a),50-22*cos(a),12*cos(a))),0,.016,.010*cos(2*a))
 clip(rig,'LaserCat_Aim',49,lambda f:move(rig,aim_(f)),1);clip(rig,'LaserCat_Zap',13,lambda f:move(rig,zap(f)),1);rest(rig);return root
KEEP=('head','lids','brows','ears','cat_head','cat_lids','cat_ears','al_head','ar_head');LODS={'StormCat_Mesh':(.32,.10),'LaserCat_Mesh':(.32,.11),'WoolBall_Mesh':(.35,.12),'RedDot_Mesh':(.6,.4),'Laser_Line':(.99,.99),**{'Wool_'+c:(.5,.22) for c in 'ABC'}}
def build_storm_grid(layout=True):
 for n,fn,p in(('01 Storm cat',storm,(0,0,0)),('02 Lightning wool',wool,(7,4,2)),('03 Ball of wool',ball,(11,0,1.5)),('04 Red dot',dot,(0,-8,0)),('05 Laser cat',post,(-6,0,0))):
  collection(n);r=fn()
  if layout:r.location=p
