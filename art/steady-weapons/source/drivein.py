# Drive-in: popcorn cannon and flip-flop launcher in one. The centipede has moved into the popcorn cart, carries the cob on his shoulder like a bazooka, and throws flip-flops full of popcorn.
# The cart stays on its place on the car. The crew turns in it, around the middle, UP above the cart's floor.
# Round effect, "Now showing": a cinema screen on two legs stands up behind a crowd, and everybody sits down for a film.
FILE='drive-in';SET='Merge';K_=.84;UP=.20*K_
exec(open(SRC+'/parts.py').read())
LOOPS=('Crew_Idle',);LIMIT={'Drive_Cart_Mesh':8200,'Drive_Crew_Mesh':20000,'Drive_Screen_Mesh':11000}
LODS={'Corn_Flop_1_Mesh':(.7,.3),'Corn_Flop_2_Mesh':(.7,.3),'Drive_Screen_Mesh':(.5,.25)}
ICON=('Drive_Cart+Drive_Crew','Crew_Throw',3,24,12);KEEP=('lids','brows')
INSPECT={'Drive_Cart':(0,0,0),'Drive_Crew':(0,0,UP),'Corn_Flop_1':(-1,0,.3),'Corn_Flop_2':(-1.7,0,.3),'Drive_Screen':(6,0,0)}
def cart():
 root=empty('Drive_Cart');b=B();g,_=harvest('popcorn','cart','x',True);add(b,g[0],swap={'showing':'drivein'});resize(b,K_);b.make('Drive_Cart_Mesh',root,sharp=58);return root
SH=V((-.255,.0,.735));CK=.66   # where the middle of the cob lies on his shoulder, and how big he still is
def crew():
 G,ns=harvest('flipflop','pede','x',False);C_,nc=harvest('popcorn','cob','x',False);PB,SEG,LEG,ARM,HEAD=(ns[k] for k in('PB','SEG','LEG','ARM','HEAD'))
 BN=dict(PB);BN.update({'cob':(SH,SH+V((0,-.2,0)),'s3'),'cobbarrel':(SH,SH+V((0,-.28,0)),'cob'),'coblids':(SH+V((0,0,.13)),SH+V((0,-.06,.13)),'cob'),'cobbrows':(SH+V((0,0,.18)),SH+V((0,-.06,.18)),'cob'),'hat':(HEAD+V((0,.01,.10)),HEAD+V((0,.01,.22)),'head')})
 rig=armature('Drive_Crew',scaled(K_,BN));b=B()
 # him, without the right flip-flop in the hand that holds the cob
 g=G[0];keep=[i for i,w in enumerate(g.w) if w!='shoe.R'];hold=set(keep);n={o:i for i,o in enumerate(keep)};b.v=[g.v[i] for i in keep];b.w=[g.w[i] for i in keep]
 for f,u,m in zip(g.f,g.uv,g.mi):
  if all(i in hold for i in f):b.f.append([n[i] for i in f]);b.uv.append([u[0],u[1]]);b.mi.append(m)
 # popcorn on the flip-flop he is about to throw
 b.bone='shoe.L';q=ns_pop=nc['flake'];f=ARM['arm.L'][1]
 for i,(x,y,z) in enumerate(((.030,-.05,.062),(.052,.0,.055),(.010,.03,.070),(.055,.06,.045))):q(b,f+V((x,y,z)),.036,50+i,6,4,False)
 # the cob, without its turntable and arms
 AX=nc['AX'];M=Matrix.Translation(SH)@Matrix.Scale(CK,4)@Matrix.Translation(V((0,.06,-AX)));back={'barrel':'cobbarrel','lids':'coblids','brow.L':'cobbrows','brow.R':'cobbrows'}
 add(b,C_[0],M,lambda w:back.get(w,'cob'),skip=lambda r,p:r in('brass','gold') and p.y>-.36 and (p.z<.09 or abs(p.x)>.140))
 # an usher's cap: a red pillbox with a gold band and a strap, a bit to the side
 b.bone='hat';b.on(T(HEAD+V((.018,.008,.108)),(-8,11,0)));b.lathe([(.098,-.030),(.104,.0),(.100,.085),(.090,.094),(0,.098)],'red',22);b.ring((0,0,.008),.104,.011,'gold',22,6);b.ring((0,0,.084),.098,.008,'gold',22,5);b.ball((0,0,.100),(.018,.018,.014),'gold',8,5)
 b.on(T((0,-.106,.046))@FRONT());b.prism(star(.030,.5),.012,'yellow',None,.002);b.M=b.stack.pop();b.M=b.stack.pop();b.bone='head';b.tube([(s_*.142*cos(t),-.045,.640-.150*sin(t)) for s_,t in[(1,pi*i/10) for i in range(11)]],.006,'gold',5)
 resize(b,K_);b.make('Drive_Crew_Mesh',None,rig=rig,sharp=55)
 S_,E_,H_=V(ARM['arm.R'][0]),None,V(ARM['arm.R'][1])
 def pose_(bend=(0,0,0),head=(0,0,0),arm=0,shoe=1,legs=lambda i,s:0,lid=0,br=0,feel=0,sq=1,kick=0,spin=0,cl=0):
  D={'root':I4};M=I4
  for i in range(4):h=V(PB['s%d'%i][0]);M=M@about(h,E3(*[x/4 for x in bend]))@(Matrix.Translation(h)@Matrix.Diagonal((1/sq**.125,1/sq**.125,sq**.25,1))@Matrix.Translation(-h));D['s%d'%i]=M
  D['head']=H=M@about((0,.0,.57),E3(*head));D['hat']=H;D['lids']=H@about(HEAD+V((0,-.09,.052)),E3(lid,0,0));D['brows']=H@Matrix.Translation(V((0,0,br)));D['feel']=H@about((0,-.03,.77),E3(feel,0,0))
  for n,(h,f,s,i) in LEG.items():D[n]=D['s%d'%i]@about(h,E3(legs(i,s),0,0))
  h,f,s=ARM['arm.L'];D['arm.L']=A=M@about(h,E3(arm,0,0));D['shoe.L']=A@about(f,None,(0,0,0),max(.02,shoe))
  D['cob']=Q=M@about(SH,E3(-kick*90,0,0),(0,kick,0));D['arm.R']=Q;D['shoe.R']=Q;D['cobbarrel']=Q@about(SH,E3(0,spin,0));D['coblids']=Q@about(SH+V((0,-.02,.130)),E3(cl,0,0));D['cobbrows']=Q@Matrix.Translation(V((0,0,br*.7)));return grown(K_,D)
 def idle(f):a=tau*(f-1)/48;w=max(0,1-abs((f-22)/3));v=max(0,1-abs((f-34)/3));return pose_((3*sin(2*a),5*sin(a),0),(3*sin(2*a+1),-3*sin(a),7*sin(a)),6*sin(2*a),1,lambda i,s:16*sin(2*a+i*1.2+(s>0)*pi),50*w,.006*sin(a),8*sin(2*a),1+.02*sin(2*a),.004*sin(2*a),360/13*3*(f-1)/48,52*v)
 def throw(f):
  # the left arm whips on frame 5 as before, and the cob spits at the same moment
  k=ease([(1,0),(3,-62),(5,78),(7,60),(13,0)],f);bd=ease([(1,0),(3,-14),(5,18),(8,6),(13,0)],f);r=ease([(1,0),(4,0),(5,.055),(8,.02),(13,0)],f)
  return pose_((bd,0,0),(-bd*.55,0,0),k,1 if f<5 else ease([(5,.02),(9,.02),(12,1.15),(13,1)],f),lambda i,s:bd*.8*(1 if (i+(s>0))%2 else -1),-18 if f<9 else 0,ease([(1,0),(3,.014),(5,-.012),(13,0)],f),-bd,ease([(1,1),(3,.90),(5,1.10),(8,.98),(13,1)],f),r,-360*(f-1)/13*1,-20)
 absclip(rig,'Crew_Throw',13,throw,1);absclip(rig,'Crew_Idle',49,idle,2);return rig
def loaded(k):
 # a flip-flop as a snack bowl, 0.6 m long like the plain ones
 n='Corn_Flop_%d'%(k+1);root=empty(n);b=B();_,nf=harvest('flipflop','shot',0);_,nc=harvest('popcorn','kernel');b=B();nf['flop'](b,(0,1)[k],I4,.60,.12,1);b.mat='glow'
 for i,(x,y,z,r) in enumerate(((0,-.13,.075,.085),(.045,-.02,.080,.085),(-.045,-.03,.090,.08),(.0,.06,.105,.08),(.05,.13,.075,.07),(-.035,.15,.08,.07),(0,-.02,.165,.07))):nc['flake'](b,(x,y,z),r,60+i+9*k,6,4,i%2==0)
 b.make(n+'_Mesh',root,sharp=45);return root
W2,H2,Z2=3.0,1.5,2.35   # half the width and height of the picture, and where its middle is
def screen():
 # 6 x 3 m of film on two legs. It looks along -Y, at its audience
 F_=['p%d'%i for i in range(1,7)];BN={'root':((0,0,0),(0,0,.4),None),'body':((0,0,.9),(0,0,2.2),'root'),'sign':((0,0,Z2+H2),(0,0,Z2+H2+.5),'body')};BN.update({n:((0,-.1,Z2),(0,-.1,Z2+.4),'body') for n in F_});BN.update({'leg.'+n:((s*1.5,0,.85),(s*1.5,0,.1),'root') for s,n in((1,'L'),(-1,'R'))});rig=armature('Drive_Screen',BN);b=B();b.bone='body'
 b.box((2*W2+.34,.16,2*H2+.34),'navy',.05,T((0,0,Z2)),2);b.box((2*W2+.04,.05,2*H2+.04),'ink',.01,T((0,-.08,Z2)),1);b.box((2*W2-.2,.04,2*H2-.2),'cream',.01,T((0,.085,Z2)),1)
 for s in(-1,1):b.tube([(s*2.6,.11,Z2-1.3),(-s*2.6,.13,Z2+1.3)],.06,'wood',6)
 b.mat='glow';P=[(x*(W2+.085),z*(H2+.085)) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))];N=44;L_=2*(2*W2+2*H2+.34)
 for k in range(N):
  t=k/N*L_
  for i in range(4):
   p,q=V((*P[i],0)),V((*P[(i+1)%4],0));l=(q-p).length
   if t<=l:c=p.lerp(q,t/l);b.ball((c.x,-.10,Z2+c.y),(.062,.05,.062),'white' if k%2 else 'yellow',6,4);break
   t-=l
 for i,n in enumerate(F_):b.bone=n;b.on(T((0,-.110-.004*i,Z2))@FRONT());b.prism([(-W2,-H2),(W2,-H2),(W2,H2),(-W2,H2)],.003,'ink',None,0,art=('film%d'%(i+1),-W2,-H2,W2,H2),back=False);b.M=b.stack.pop()
 b.mat='paint';b.bone='body'
 # curtains, pulled to the sides, and a pelmet
 for s in(-1,1):
  for k in range(4):x=s*(W2+.06-.135*k);b.tube([(x,-.17,Z2-H2-.10+.05*k),(x+s*.02,-.19,Z2-.4),(x-s*.03*k,-.18,Z2+H2+.05)],[(.10,.07),(.085,.07),(.10,.07)],'red',7,sm=2)
 for k in range(12):x=-W2+.27+(2*W2-.54)*k/11;b.ball((x,-.17,Z2+H2-.03),(.30,.075,.20),'red' if k%2 else 'coral',10,6)
 # tubs of popcorn on the corners, of course
 pop=harvest('popcorn','kernel')[1]
 for s in(-1,1):
  b.on(T((s*(W2-.35),0,Z2+H2+.17)));pop['tub'](b,.22,.32,.55,20,2,.03)
  for k in range(7):a=tau*k/6;r=.19*(k<6);pop['flake'](b,(r*cos(a),r*sin(a),.60+.12*(k==6)),.15,70+k,6,4,False)
  b.M=b.stack.pop()
 b.bone='sign';b.tube([(-.7,0,Z2+H2+.1),(-.7,0,Z2+H2+.45)],.05,'steel',6);b.tube([(.7,0,Z2+H2+.1),(.7,0,Z2+H2+.45)],.05,'steel',6);b.on(T((0,-.02,Z2+H2+.80)));b.box((2.10,.12,1.10),'gold',.04,None,2);b.on(T((0,-.066,0))@FRONT());b.prism([(-.98,-.49),(.98,-.49),(.98,.49),(-.98,.49)],.01,'navy',None,0,art=('showing',-.98,-.49,.98,.49),back=False);b.M=b.stack.pop();b.on(T((0,.066,0))@BACK());b.prism([(-.98,-.49),(.98,-.49),(.98,.49),(-.98,.49)],.01,'navy',None,0,art=('drivein',-.98,-.49,.98,.49),back=False);b.M=b.stack.pop();b.M=b.stack.pop()
 # two legs in odd flip-flops
 flop=harvest('flipflop','shot',0)[1]['flop']
 for s,n,k in((1,'L',1),(-1,'R',2)):b.bone='leg.'+n;b.tube([(s*1.5,0,.95),(s*1.56,-.03,.50),(s*1.5,0,.16)],[.17,.13,.12],'joey',10,sm=3,ends=True);b.ball((s*1.5,-.12,.17),(.17,.30,.12),'joey',12,6);flop(b,k,T((s*1.5,-.12,.07),(0,0,180)),.95,.10,1,s)
 b.make('Drive_Screen_Mesh',None,rig=rig,sharp=45)
 def pose_(up=0,k=1,sq=1,tilt=0,sway=0,pic=1,tap=0,sign=0):
  D={'root':I4};M=Matrix.Translation(V((0,0,up)))@E3(tilt,sway,0).to_4x4()@Matrix.Diagonal((k/sq**.4,k/sq**.4,k*sq,1));D['body']=M;D['sign']=M@about((0,0,Z2+H2),E3(0,sign,0))
  for i,n in enumerate(F_):D[n]=M@about((0,-.11,Z2),None,(0,0,0),1 if i+1==pic else .001)
  for s,n in((1,'L'),(-1,'R')):D['leg.'+n]=M@about((s*1.5,.30,.05),E3(-tap*(s>0),0,0))
  return D
 def up(f):return pose_(ease([(1,-.2),(6,.55),(10,0),(14,0)],f),ease([(1,.02),(6,1.06),(10,1),(14,1)],f),ease([(1,1),(7,1.18),(10,.80),(12,1.07),(14,1)],f),0,0,1,0,ease([(1,0),(10,-9),(12,6),(14,0)],f))
 # 3, 2, 1, ten pictures of a chase, and the end. The game stretches the clip to the length of the film
 def film(f):a=tau*(f-1)/12;p=1 if f<9 else 2 if f<17 else 3 if f<25 else 6 if f>=51 else 4+((f-25)//4)%2;return pose_(0,1,1+.008*sin(2*a),0,.5*sin(a),p,max(0,16*sin(2*a)),1.5*sin(a))
 def down(f):return pose_(ease([(1,0),(4,.3),(10,-.2)],f),ease([(1,1),(4,1.05),(10,.02)],f),ease([(1,.86),(4,1.12),(10,1)],f),0,0,6)
 absclip(rig,'Screen_Up',14,up,1);absclip(rig,'Screen_Down',10,down,1);absclip(rig,'Screen_Film',61,film,1);return rig
def build():
 collection('Drive-in');return [cart(),crew(),loaded(0),loaded(1),screen()]
