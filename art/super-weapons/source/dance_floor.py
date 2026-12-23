# Dance floor: the bass drops. A giant, bored largemouth bass falls out of the sky onto a giant record.
# He is a fish out of water, so he flops, up into a headspin, with the armadillo spinning on his tail. Then he drills himself
# into the ground, and three seconds later he falls out of the sky again. Everybody takes it for the new dance and copies him.
ATLAS='Super2'
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/pinball.py',encoding='utf8').read())
# the record and the light have a map and two materials of their own, so the atlas they share with Kraken stays as it is
MATS+=['show','beam'];_mat=materials
def materials():
 _mat();i=bpy.data.images.load(SRC+'/maps/Super_Show.png',check_existing=True);i.pack()
 for k,n in(('show','M_Super_Show'),('beam','M_Super_Beam')):
  m=bpy.data.materials.new(n);m.use_nodes=True;q=m.node_tree;b=q.nodes['Principled BSDF'];MAT[k]=m;a=q.nodes.new('ShaderNodeTexImage');a.image=i;a.location=(-700,300);q.links.new(a.outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.24
  if k=='beam':
   f=q.nodes.new('ShaderNodeMath');f.operation='MULTIPLY';f.inputs[1].default_value=.34;f.location=(-350,0);q.links.new(a.outputs[1],f.inputs[0]);q.links.new(f.outputs[0],b.inputs['Alpha']);q.links.new(a.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.1;m.surface_render_method='BLENDED';m.use_backface_culling=False
REG.update({'label':(0,0,2048,2048),'groove':(2048,0,2048,2048),**{'beam%d'%i:(i*408,2048,408,2048) for i in range(5)}})     # their map is 1024 wide
at=lambda c,M,o=V((0,0,0)):Matrix.Translation(V(c)+V(o))@M@Matrix.Translation(-V(c))
def ev(k):return Matrix.Scale(max(.002,k),4)
STAR_Z=11.5                         # the armadillo's root hangs this high above the root of the fish, both at the same scale
CZ=1.62;NS=6;SL=1.12;FZ=1.92        # middle of the armadillo's shell in his own units. Fish: spine bones, their length, height of his middle when he lies there
def spine_y(i):return (i-(NS-1)/2)*SL   # bone 1 is the head end (-Y)
# ------------------------------------------------------------------ the bass, 9 m
def bass():
 root=empty('MegaBass');O=V((0,0,FZ));bn={'root':((0,0,0),None)}
 for i in range(NS):bn['s%d'%(i+1)]=(O+V((0,spine_y(i),0)),'root')
 bn.update({'jaw':(O+V((0,-2.05,-.55)),'s1'),'fin':(O+V((0,3.35,0)),'s6'),'fin_L':(O+V((1.45,-1.1,-.55)),'s2'),'fin_R':(O+V((-1.45,-1.1,-.55)),'s2'),'lids':(O+V((0,-2.05,.80)),'s1'),'chain':(O+V((0,-.75,.9)),'s2'),'eq_1':((0,0,0),'root'),'eq_2':((0,0,0),'root'),'eq_3':((0,0,0),'root')})
 rig=armature('MegaBass_Rig',bone_table(bn),root);b=B()
 def bw(y):
  q=y/SL+(NS-1)/2;i=max(0,min(NS-1,int(floor(q))));f=max(0,min(1,q-i));j=min(NS-1,i+1);return {'s%d'%(i+1):1-f,'s%d'%(j+1):f} if f>.02 and i!=j else {'s%d'%(i+1):1}
 with b.on(Matrix.Translation(O)):
  R_=[(-2.30,.52,.55,-.10),(-3.10,.92,.98,-.12),(-3.36,1.10,1.18,-.10),(-3.02,1.27,1.42,-.02),(-2.35,1.45,1.68,.06),(-1.4,1.58,1.90,.12),(-.3,1.58,1.94,.12),(.8,1.40,1.76,.08),(1.8,1.08,1.40,.04),(2.6,.72,.98,0),(3.2,.44,.64,0),(3.6,.34,.56,0)]
  def w0(i,y):return {'jaw':.42,'s1':.58} if i<3 else {'s1':1} if y<-2.2 else bw(y)
  # upper and lower lip open and close with the jaw: the lower half of the mouth belongs to it
  v0=len(b.v);b.loft([((0,y,z),X*a,Z*h) for y,a,h,z in R_],lambda i,j:'mouth' if i==0 else 'lip' if i==1 else 'scales2',24,ws=[w0(i,r[0]) for i,r in enumerate(R_)],uv=lambda u,v:(u,max(0,(v-.18)/.82)))
  for i in range(v0,len(b.v)):
   p=b.v[i]-O
   if p.y<-2.9:k=smoothstep(.15,-.45,p.z);b.w[i]={'jaw':k,'s1':1-k} if 0<k<1 else {'jaw' if k else 's1':1}
  n=26;P_=[(1.02*sin(tau*i/n),-3.30,-.10-1.10*cos(tau*i/n)) for i in range(n)]
  b.tube(P_,.25,'lip',8,up=Y,closed=True);k=n*8
  for i in range(len(b.v)-k,len(b.v)):q=smoothstep(.15,-.45,(b.v[i]-O).z);b.w[i]={'jaw':q,'s1':1-q} if 0<q<1 else {'jaw' if q else 's1':1}
  b.bone='jaw';b.ball((0,-2.75,-.75),(.55,.70,.20),'tongue',12,6)
  # dorsal fin with spikes, belly fin, tail
  D_=[(-1.25,1.75),(-1.45,2.75),(-.95,2.45),(-.65,3.05),(-.15,2.65),(.25,3.05),(.65,2.50),(1.15,2.62),(1.55,1.35)];v0=len(b.v);b.prism(D_,.24,'bassfin','bassfin',.06,SIDE())
  for i in range(v0,len(b.v)):b.w[i]=bw((b.v[i]-O).y)
  v0=len(b.v);b.prism([(1.25,-1.35),(1.55,-2.15),(2.25,-1.85),(2.25,-.95)],.22,'bassfin','bassfin',.05,SIDE())
  for i in range(v0,len(b.v)):b.w[i]=bw((b.v[i]-O).y)
  b.bone='fin';b.prism([(3.25,-.45),(3.9,-1.05),(5.0,-1.95),(5.35,-1.70),(4.75,-.10),(5.35,1.60),(5.05,1.85),(3.9,1.0),(3.25,.45)],.32,'bassfin','bassdk',.09,SIDE())
  for z in(-1.0,-.45,.45,1.0):b.tube([(0,3.9,z*.45),(0,4.75,z*1.05)],(.20,.05),'bassdk',5,up=Z)
  for s in(-1,1):
   b.bone='fin_L' if s>0 else 'fin_R';b.prism([(0,.18),(1.15,.05),(1.85,-.75),(1.35,-.80),(1.10,-1.15),(.70,-.90),(0,-.42)],.20,'bassfin','bassfin',.05,frame(V((s*.72,.62,-.28)).normalized(),V((0,.35,.94)).normalized(),V((s*.72,.62,-.28)).cross(V((0,.35,.94))).normalized(),(s*1.42,-1.1,-.50)))
   b.bone='s1';c=V((s*1.10,-2.12,.78));d=V((s*.86,-.56,.14)).normalized();b.eye(c,.62,d,look=(-.10*s,-.14),art='eyemad',n=20,flat=.6,rim='ink')
   # nothing impresses him
   b.bone='lids';b.lid(c,.62,d,Z,'bassdk',.42,roll=8*s,n=14)
   b.bone='s1';b.lathe([(.70,-.22),(.86,0),(.82,.36),(.52,.50),(0,.52)],['ink','coral','coral','gold','gold'],20,aim((s*1.48,-.98,.62),(s,0,.10)));b.disc((s*2.01,-.98,.675),(s,0,.10),.42,'face05',18)
   for q in(-.45,-.1,.25):b.tube([(s*1.50,q-.55,.35-.0),(s*1.60,q-.42,-.25),(s*1.42,q-.55,-.85)],.055,'bassdk',5,sm=2)
  b.bone='s1';b.tube([(s*1.72,-.98,z) for s,z in((-1,.95),(-.98,1.55),(-.62,2.18),(0,2.42),(.62,2.18),(.98,1.55),(1,.95))],[(.27,.15)]*7,'coral',8,up=Y,sm=2)
  # gold chain with his number
  b.bone='chain';n=24
  for i in range(n):t=tau*i/n;b.ball((1.70*sin(t),-.42+.20*cos(t),.10-2.08*cos(t)),.235,'gold',8,5)
  b.lathe([(.60,-.15),(.60,.12)],'gold',18,aim((0,-.72,-2.02),(0,-1,-.35)));b.disc((0,-.845,-2.065),(0,-1,-.35),.54,'face05',18)
 # he lands on a record as wide as the road. Three rings, one step each, and every ring turns and bounces on its own
 for i,(r0,r1,z) in enumerate(((0,2.35,.44),(2.35,4.45,.32),(4.45,6.55,.20))):
  b.bone='eq_%d'%(i+1);b.mat='show'
  if i:b.lathe([(r0-.12,z),(r1-.16,z)],'groove',56,cap=False,uv=lambda u,v,i=i:(u,(i-1+v)/2))
  else:b.disc((0,0,z),Z,r1-.16,'label',56)
  b.mat='paint';b.lathe([(r1-.20,z-.03),(r1-.16,z+.05),(r1-.03,z+.05),(r1,z-.02),(r1,-1.1)],'gold' if i!=1 else 'coral',56,cap=False)
 b.mat='glow'
 for k in range(28):t=tau*k/28;b.ball((6.44*sin(t),6.44*cos(t),.27),.15,('glowgold','glowpink','glowteal','glowwhite')[k%4],6,4)
 b.mat='paint'
 b.make('MegaBass_Mesh',rig=rig,sharp=55)
 def fish(D,C,wave=(0,0),arch=0,pitch=0,roll=0,yaw=0,sq=1,jaw=0,fin=0,fl=0,lid=0):
  th=[(i-(NS-1)/2)*arch+wave[0]*sin(wave[1]-i*1.05) for i in range(NS)];P=[V((0,0,0))]
  for i in range(1,NS):a=radians((th[i-1]+th[i])/2);P.append(P[-1]+V((0,cos(a),sin(a)))*SL)
  m=sum(P,V((0,0,0)))/NS;W=(scl(1/sqrt(sq),1/sqrt(sq),sq) if sq!=1 else I4)@Matrix.Translation(C)@rot('Z',yaw)@rot('Y',roll)@rot('X',pitch);S={}
  for i in range(NS):S[i]=W@Matrix.Translation(P[i]-m)@rot('X',th[i])@Matrix.Translation(-(O+V((0,spine_y(i),0))));D['s%d'%(i+1)]=S[i]
  D['jaw']=S[0]@at(bn['jaw'][0],rot('X',jaw));D['lids']=S[0]@at(bn['lids'][0],rot('X',lid));D['fin']=S[NS-1]@at(bn['fin'][0],rot('X',fin));D['chain']=S[1]@at(bn['chain'][0],rot('X',-.5*pitch*0+6*sin(wave[1])))
  for s,n in((1,'fin_L'),(-1,'fin_R')):D[n]=S[1]@at(bn[n][0],rot('Y',-s*fl))
  return D
 def eq(D,r,h,beat,turn):
  # r: how far the record has opened, h: how high, beat: bounce of the rings, turn: degrees
  for i in range(3):D['eq_%d'%(i+1)]=rot('Z',turn*(1,-.55,.32)[i])@scl(max(.002,r),max(.002,r),max(.002,h*(1+beat*(.55,.8,1.2)[i]*max(0,sin(beat_at(i))))))
  return D
 T_=[0]
 def beat_at(i):return tau*(T_[0]-15)/11.25-i*.9
 def worm(a):return dict(wave=(33,a),jaw=9+8*sin(a),fin=34*sin(a-6.2),fl=24*sin(a),lid=4*sin(a))
 HEAD=4.26                          # height of his middle when he stands on his lips
 def drop(f):
  # 1 to 16 falls, 16 hits, one tired bounce, 30 to 46 flops, 46 to 53 kicks up, headspin until 77, then he drills himself into the ground. Three seconds
  t=f-1;T_[0]=t;D={'root':I4};a=tau*(t-30)/11.25
  if t<15:u=t/15;fish(D,V((0,0,FZ+27*(1-u**1.7))),wave=(5,t*.9),pitch=3*sin(t*.7),roll=5*sin(t*.55),jaw=4,fin=16*sin(t*1.1),fl=62+12*sin(t*1.5),lid=0)
  elif t<20:fish(D,V((0,0,FZ)),sq=keys(t,[(15,.50),(17,.58),(20,1.10)]),arch=0,jaw=keys(t,[(15,34),(20,8)]),fl=70,lid=-30)
  elif t<30:u=(t-20)/10;fish(D,V((0,0,FZ+2.6*4*u*(1-u))),arch=-17*sin(pi*u),pitch=0,roll=10*sin(pi*u),jaw=10,fin=20*sin(t),fl=50*sin(t*.9),lid=0)
  elif t<46:
   w=smoothstep(30,33,t)*(1-smoothstep(43,46,t));k=worm(a);k['wave']=(33*w,a);k['fin']*=w;k['fl']=k['fl']*w+30*(1-w);fish(D,V((0,0,FZ+.42*w+.35*w*abs(sin(a)))),sq=keys(t,[(30,.80),(33,1.0),(43,1),(46,.84)]),**k)
  else:
   # one flop too many, and he stands on his lips. Goes round and round, never changes his face
   up=keys(t,[(46,0),(51.5,1.10),(54,.98),(56,1)]);sp=max(0,t-50);yaw=-30*sp*min(1,sp/8) if t<77 else -30*27-30*(t-77)-5.5*(t-77)**2;dr=max(0,(t-77)/12);wob=6*smoothstep(52,58,t)*(1-smoothstep(74,79,t))
   z=FZ+(HEAD-FZ)*max(0,min(1,up))+1.7*max(0,sin(pi*min(1,(t-46)/8)))+.18*abs(sin(tau*(t-54)/22.5))*(54<t<77)-10.6*dr**1.25
   fish(D,V((0,0,z)),wave=(13*smoothstep(50,56,t)*(1-smoothstep(77,82,t)),tau*(t-54)/11.25),arch=keys(t,[(46,0),(50,-15),(56,7),(77,3),(82,0)]),pitch=90*up,roll=wob*sin(t*.42),yaw=yaw,sq=keys(t,[(46,.84),(49,1.12),(54,.90),(58,1.0),(77,1.0),(79,.90),(83,1.06)]) if t<77 else 1,jaw=-2,fin=12*sin(t*1.1),fl=keys(t,[(46,30),(54,78),(76,78),(80,10)]),lid=keys(t,[(46,0),(50,-34),(56,-26)]))
  r=keys(t,[(14.4,.30),(18,1.06),(21,1.0),(85,1.0),(89,.05)]);h=keys(t,[(14.4,0),(16,1.5),(20,.9),(24,1.0),(84,1.0),(89,0)]);return eq(D,r if h>.003 else .002,h,.30*smoothstep(20,26,t)*(1-smoothstep(78,86,t)),7*(t-15)+.16*max(0,t-50)**2)
 def loop(f):
  a=tau*(f-1)/24;D={'root':I4};fish(D,V((0,0,FZ+.12+.35*abs(sin(a)))),**worm(a));T_[0]=0;return eq(D,.002,.002,0,0)
 def spin(f):
  # the headspin on its own, one turn, if the game wants to keep him there for longer
  a=tau*(f-1)/12;D={'root':I4};T_[0]=15;fish(D,V((0,0,HEAD+.18*abs(sin(a)))),wave=(13,a),arch=5,pitch=90,yaw=-30*(f-1),roll=4,jaw=-2,fin=12*sin(a),fl=78,lid=-26);return eq(D,1,1,0,0)
 clip(rig,'Bass_Drop',91,lambda f:move(rig,drop(f)),1);clip(rig,'Bass_Worm',25,lambda f:move(rig,loop(f)),1);clip(rig,'Bass_Headspin',13,lambda f:move(rig,spin(f)),1);rest(rig);return root
# ------------------------------------------------------------------ the armadillo, borrowed from the disco ball
def phones(b,bone,M):
 b.bone=bone
 with b.on(M):
  b.tube([(s*.66,-.06,CZ+z) for s,z in((-1,1.28),(-1.0,1.62),(-.66,2.08),(0,2.24),(.66,2.08),(1.0,1.62),(1,1.28))],[(.10,.07)]*7,'coral',8,up=Y,sm=2)
  for s in(-1,1):b.lathe([(.22,-.10),(.29,0),(.27,.13),(.17,.19),(0,.20)],['ink','coral','coral','gold','gold'],16,aim((s*.58,-.08,CZ+1.24),(s,0,.05)))
def borrow_dillo(rigname,meshes,M,pre,gold=False):
 bo=borrow_rig('more-weapons','disco-ball.blend',rigname);got=borrow('more-weapons','disco-ball.blend',meshes,'W3');nx,ny,nw,nh=REG['mirror'];tx,ty,tw,th=REG['goldmirror'];out=[]
 for n in meshes:
  o=got[n];o.data.transform(M)
  for v in o.vertex_groups:v.name=pre+v.name if v.name!='root' else 'root'
  if gold:
   for l in o.data.uv_layers[0].data:
    x,y=l.uv[0]*4096,(1-l.uv[1])*4096
    if nx<=x<=nx+nw and ny<=y<=ny+nh:l.uv=((tx+x-nx)/4096,1-(ty+y-ny)/4096)
  out.append(o)
 return {n:(M@p,pa) for n,(p,pa) in bo.items()},out
def groove(D,BP,pre,bo,head=(0,0,0),af=(0,0,0),al=I4,ar=I4,ll=(0,0,0),lr=(0,0,0),tail=0,shell=0):
 D[pre+'body']=bo;D[pre+'shell']=bo@at(BP['body'][0],rot('Z',shell));R3=lambda e:rot('Z',e[2])@rot('Y',e[1])@rot('X',e[0]);D[pre+'head']=bo@at(BP['head'][0],R3(head));D[pre+'afro']=D[pre+'head']@at(BP['afro'][0],R3(af))
 D[pre+'arm.L']=bo@at(BP['arm.L'][0],al);D[pre+'arm.R']=bo@at(BP['arm.R'][0],ar);D[pre+'leg.L']=bo@at(BP['leg.L'][0],R3(ll));D[pre+'leg.R']=bo@at(BP['leg.R'][0],R3(lr));D[pre+'tail']=bo@at(BP['tail'][0],rot('Z',tail));return D
def names(BP,pre):return {pre+n:(p,(pre+pa if pa!='root' else 'root') if pa else None) for n,(p,pa) in BP.items() if n!='root'}
def star_():
 """Hangs over the spot where the bass is about to land. The origin is the middle of his shell"""
 root=empty('DiscoStar');M=Matrix.Scale(2.1,4)@Matrix.Translation((0,0,-CZ));BP,obs=borrow_dillo('Disco_Rig',['Disco_Shell','Disco_Body'],M,'',True);bn={'root':((0,0,0),None),**names(BP,''),'stars':((0,0,0),'root'),'beams_a':((0,0,0),'root'),'beams_b':((0,0,0),'root')};rig=armature('DiscoStar_Rig',bone_table(bn),root);b=B();phones(b,'head',M)
 b.bone='stars';b.mat='glow'
 for i in range(12):a=tau*i/12;r=3.45+.45*(i%2);p=V((r*sin(a),-r*cos(a),.7*sin(a*2)));b.prism(star(.42 if i%2 else .62,.46,5,.2*i),.14,('glowgold','glowpink','glowteal')[i%3],'glowwhite',.03,aim(p,p.normalized(),up=Z))
 b.mat='paint';e=b.make('extra',rig=rig,sharp=50)
 for o in obs:o.parent=rig;m=o.modifiers.new('Rig','ARMATURE');m.object=rig
 join([e]+obs,'DiscoStar_Mesh')
 # beams of light, a mesh of their own so the game can fade them or leave them out
 b=B();b.mat='beam'
 for i in range(10):
  b.bone='beams_a' if i%2 else 'beams_b';a=tau*i/10;d_=V((sin(a),-cos(a),-.38 if i%2 else -.16)).normalized();l=16.5 if i%2 else 14.5
  with b.on(aim((0,0,0),d_)):b.loft([((0,0,1.7+(l-1.7)*k/3),X*(.30+1.15*k/3),Y*(.30+1.15*k/3)) for k in range(4)],'beam%d'%(i%5),10,cap=False,uv=lambda u,v:(.2+.6*u,v),fix=False)
 b.make('DiscoStar_Beams',rig=rig,sharp=180)
 def party(f,k=1,spin=0,light=1):
  # same three seconds as the fish: hangs beside him, winds everybody up, points down on frame 16, dances, then jumps onto his tail
  # and spins against him. When the fish is gone he stands on nothing for a moment, looks down and floats back to his place
  t=f-1;a=tau*t/90;b4=tau*t/22.5;up=keys(t,[(0,.25),(4,1.15),(10,1.25),(14.5,-1),(24,-.9),(34,.0),(80,.0),(90,.25)]);u=sin(b4*.5)*smoothstep(26,32,t)*(1-smoothstep(42,46,t))
  on_=smoothstep(45,53,t)*(1-smoothstep(82,89.9,t));ride=smoothstep(51,55,t)*(1-smoothstep(77,80,t));gone=smoothstep(77,80,t)*(1-smoothstep(83,87,t));side=1-on_;hop=2.6*max(0,sin(pi*max(0,min(1,(t-45)/8))))
  p=V((7.6*side,1.6*side,-1.0*side+(-.05)*on_+hop-.55*gone*sin(pi*min(1,max(0,(t-79)/6)))));tw=360*3*smoothstep(50,80,t)
  bo=Matrix.Translation(p+Z*((.22*sin(b4)+.7*keys(t,[(10,0),(13,.7),(16,-1),(22,.3),(30,0)]))*side))@rot('Y',7*sin(b4*.5)*(1-ride)+8*ride*sin(t*.5))@rot('X',6*sin(b4)*(1-ride)+16*gone)@Matrix.Scale(k,4)@rot('Z',spin+tw)
  wv=26*sin(t*1.5)*gone
  D=groove({'root':I4,'stars':Matrix.Translation(p)@rot('Z',360*t/90+tw/3)@Matrix.Scale(k*(1+.06*sin(b4*2)),4)},BP,'',bo,(8*sin(b4*2)*(1-ride)+22*gone-14*ride,10*sin(b4*.5)*(1-ride),14*sin(b4*.5)*(1-ride)),(7*sin(b4*2-1),5*sin(b4-1),0),rot('Y',-34-52*up*(1-ride)-38*u-8*ride+wv),rot('Y',34+52*up*(1-ride)-38*u+8*ride+wv),(30*sin(b4)*(1-ride)*(1-gone)+wv,-58*ride,8),(-30*sin(b4)*(1-ride)*(1-gone)-wv,58*ride,-8),22*sin(b4*2),-720*t/90)
  L_=max(.002,k*light*(keys(t,[(0,.80),(12,.80),(15,.02),(16.5,1.1),(20,1),(82,1),(90,.80)])))
  D['beams_a']=Matrix.Translation(p)@rot('Z',360*t/90+tw/3)@Matrix.Scale(L_,4);D['beams_b']=Matrix.Translation(p)@rot('Z',-360*t/90-tw/3)@Matrix.Scale(L_,4);return D
 def buildup(f):
  # three seconds that everybody on the map understands: he flies up over the spot, grows, spins faster and faster, and his light
  # closes three times until it is one bright column that shows where the drop will land. Ends on frame 1 of Star_Party
  t=f-1;c=smoothstep(0,22,t)*(1-smoothstep(78,90,t));k=1+.55*c+.05*c*sin(tau*t/11.25);sp=360*7*(t/90)**2.4;D=party(1+8*c,k,sp);M_=Matrix.Translation(V((-7.6*c,-1.6*c,7.5*c)));D={n:(M_@m if n!='root' else m) for n,m in D.items()}
  p=M_@V((7.6,1.6,-1.0));w=1-c*keys(t,[(0,0),(22,.08),(30,.50),(36,.12),(45,.62),(51,.16),(60,.76),(90,.76)]);h=1+(1-w)*3.4*c
  for n,s_ in(('beams_a',1),('beams_b',-1)):D[n]=Matrix.Translation(p)@rot('Z',s_*sp*3/7)@scl(.80*w,.80*w,.80*h)
  return D
 clip(rig,'Star_BuildUp',91,lambda f:move(rig,buildup(f)),1)
 clip(rig,'Star_Party',91,lambda f:move(rig,party(f)),1)
 clip(rig,'Star_Appear',25,lambda f:move(rig,party(1,keys(f-1,[(0,.01),(14,1.2),(19,.94),(24,1)]),720*(1-smoothstep(0,24,f-1)),smoothstep(12,24,f-1))),1);clip(rig,'Star_Vanish',21,lambda f:move(rig,party(1,keys(f-1,[(0,1),(4,1.12),(19,.01),(20,.002)]),-720*smoothstep(3,20,f-1),1-smoothstep(0,8,f-1))),1);rest(rig);return root
def tiles():
 """One light-up tile, 2.6 m wide, in five colours. The game lays them out on the ground like a chessboard"""
 out=[]
 for i in range(5):
  r=empty('Tile_%d'%(i+1));b=B();b.box((2.6,2.6,.10),'navy',.03,T((0,0,.05)),1);b.mat='glow';b.prism([(-1.14,-1.14),(1.14,-1.14),(1.14,1.14),(-1.14,1.14)],.05,'tile%d'%i,'tile%d'%i,.02,T((0,0,.105)),art=('tile%d'%i,-1.14,-1.14,1.14,1.14),back=False);b.make('DanceTile_%d'%(i+1),r,sharp=35);r.location=(i*3,0,0);out.append(r)
 # a wall of light for every colour, 1 m high. The game stands it on a tile and stretches it on the beat
 for i in range(5):
  r=empty('Shaft_%d'%(i+1));b=B();b.mat='beam';v=[b.vt((x*k,y*k,z)) for k,z in((1.10,0),(1.22,1)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]
  for j in range(4):b.fc([v[j],v[(j+1)%4],v[4+(j+1)%4],v[4+j]],'beam%d'%i,[(.05,.38),(.95,.38),(.95,1),(.05,1)])
  b.make('DanceShaft_%d'%(i+1),r,sharp=30);r.location=(i*3,4,0);out.append(r)
 return out[0]
# ------------------------------------------------------------------ car part: DJ Dillo scratches the fish
def booth():
 root=empty('DJBooth');M=Matrix.Translation((0,.115,.030))@Matrix.Scale(.80,4);BP,obs=borrow_dillo('Dillo_Rig',['Dillo_Shell','Dillo_Body'],M,'dj_');U=M@Matrix.Scale(.205,4)
 DL,DR,BU=V((.150,-.125,.262)),V((-.150,-.125,.262)),V((0,-.185,.262));FM_=Matrix.Translation(DL+Z*.040)@rot('Y',90)@Matrix.Scale(.40,4)@Matrix.Translation((0,.02,-.60));fb=borrow_rig('more-weapons','loud-speakers.blend','Bass_Rig')
 bn={'root':((0,0,0),None),'deck_L':(DL,'root'),'deck_R':(DR,'root'),'button':(BU,'root'),'eq_1':((0,-.232,.05),'root'),'eq_2':((0,-.232,.05),'root'),**names(BP,'dj_')}
 for n,(p,pa) in fb.items():bn['fish_'+n]=(FM_@p,'fish_'+pa if pa else 'root')
 rig=armature('DJBooth_Rig',bone_table(bn),root);b=B();b.bone='root'
 b.box((.58,.50,.030),'navy',.010,T((0,0,.015)));[b.ball((x,y,.031),.017,'gold',6,3) for x in(-.25,.25) for y in(-.21,.21)]
 b.box((.56,.235,.205),'coral',.020,T((0,-.120,.135)),1);b.box((.585,.255,.026),'cream',.010,T((0,-.120,.246)),1)
 for s in(-1,1):b.disc((s*.215,-.2385,.115),-Y,.058,'cone',16,bulge=.008);b.ring((0,0,0),.060,.009,'chrome',16,5,M=FRONT((s*.215,-.2375,.115)));b.disc((s*.281,-.12,.135),(s,0,0),.072,'face05',16)
 b.prism([(-.130,-.0325),(.130,-.0325),(.130,.0325),(-.130,.0325)],.012,'navy','gold',.003,FRONT((0,-.242,.190)),art=('dropit',-.130,-.0325,.130,.0325));b.box((.27,.010,.105),'ink',.004,T((0,-.236,.095)),1)
 for i in range(8):b.bone='eq_%d'%(i%2+1);h=(.045,.075,.06,.09,.085,.055,.08,.05)[i];b.box((.024,.010,h),('eqteal','eqlime','eqyel','eqcor')[(i*3)%4],.002,T((-.108+.031*i,-.243,.048+h/2)),1);b.mat='paint'
 for c,n in((DL,'deck_L'),(DR,'deck_R')):b.bone='root';b.lathe([(.122,-.004),(.126,.008),(.118,.012)],'chrome',22,Matrix.Translation(c));b.bone=n;b.lathe([(.112,.010),(.112,.020)],'ink',22,Matrix.Translation(c),cap=False);b.disc(c+Z*.0205,Z,.112,'record',22)
 b.bone='root';b.tube([DR+V((-.095,.085,.0)),DR+V((-.095,.085,.045)),DR+V((-.060,.03,.040)),DR+V((-.04,.0,.030))],.007,'chrome',6,sm=2);b.lathe([(.040,-.002),(.040,.010)],'gold',16,Matrix.Translation(BU));b.bone='button';b.mat='glow';b.lathe([(.031,.008),(.031,.026),(.020,.034),(0,.035)],'glowred',14,Matrix.Translation(BU));b.mat='paint';b.bone='root'
 for i in range(3):b.box((.010,.050,.006),'ink',.001,T((-.024+.024*i,-.095,.262)),1);b.box((.018,.012,.014),'gold',.003,T((-.024+.024*i,-.105+.012*i,.267)),1)
 phones(b,'dj_head',U);parts=[b.make('booth',rig=rig,sharp=50)];fi=borrow('more-weapons','loud-speakers.blend',['Speakers_Bass'],'W3')['Speakers_Bass'];fi.data.transform(FM_)
 for v in fi.vertex_groups:v.name='fish_'+v.name
 for o in obs+[fi]:o.parent=rig;m=o.modifiers.new('Rig','ARMATURE');m.object=rig;parts.append(o)
 join(parts,'DJBooth_Mesh');a_=B()
 for y in(-.13,.13):a_.tube([(-.08,y,-.012),(-.33,y,-.012)],.022,'steel',8,ends=True);a_.ring((0,0,0),.045,.02,'chrome',12,6,M=frame(X,Z,-Y,(-.355,y,-.012)))
 a_.make('DJBooth_RoofArms',root)
 AR=lambda s,fw,dn:rot('Z',-s*fw)@rot('Y',s*dn)
 def dj(f,N=48,go=0,t=0):
  a=tau*(f-1)/N;b2=4*a;sc=24*sin(b2);D={'root':I4}
  bo=at(BP['body'][0],rot('Y',5*sin(2*a))@rot('Z',7*sin(2*a)),Z*(.010*abs(sin(b2/1.0))));al=AR(1,62+9*sin(b2),26);ar=rot('Y',62+6*sin(b2))@rot('Z',14)     # one paw on the record, one at his ear
  groove(D,BP,'dj_',bo,(9*sin(b2),4*sin(2*a),-8+8*sin(2*a)),(7*sin(b2-1),0,0),al,ar,(0,-5*sin(2*a),0),(0,-5*sin(2*a),0),20*sin(2*a),12*sin(a));D['deck_L']=at(DL,rot('Z',sc));D['deck_R']=at(DR,rot('Z',-720*(f-1)/N));D['button']=I4
  for i in(1,2):D['eq_%d'%i]=at((0,-.232,.048),scl(1,1,.72+.28*sin(b2*2+i*2.4)))
  D['fish_root']=D['deck_L'];return D
 def fishy(D,M_,wag):
  D['fish_root']=M_;g=lambda n:bn['fish_'+n][0];D['fish_head']=M_@at(g('head'),rot('Z',-wag*.5));D['fish_jaw']=D['fish_head'];D['fish_tail']=M_@at(g('tail'),rot('Z',wag));D['fish_fin']=D['fish_tail']@at(g('fin'),rot('Z',wag));D['fish_chain']=M_;return D
 def play(f):D=dj(f);return fishy(D,D['deck_L'],10*sin(tau*(f-1)/48*3))
 def drop(f):
  # paw up, paw up, paw up ... and down on the button on frame 11. The record throws the fish, who was lying comfortably
  t=f-1;D=dj(1);hi=keys(t,[(0,0),(5,1),(8,1.12),(10,-.1),(14,-.1),(24,0)]);w=1-smoothstep(20,29,t);jit=.012*max(0,1-abs(t-11)/5)*sin(t*3)
  bo=at(BP['body'][0],rot('X',-7*hi*w),Z*(.03*max(0,hi)*w+jit));lerp=lambda A,B_,q:A.to_quaternion().slerp(B_.to_quaternion(),q).to_matrix().to_4x4();q=min(1,t/4)*(1-smoothstep(21,29,t))
  groove(D,BP,'dj_',bo,(9*0-10*hi*w,0,-8),(-9*hi*w,0,0),AR(1,62,26),lerp(rot('Y',62)@rot('Z',14),rot('Y',78) if hi>.3 else AR(-1,78,30),q),(0,0,0),(0,0,0),0,0)
  pr=max(0,1-abs(t-11.5)/3);D['button']=Matrix.Translation(Z*-.016*pr);u=max(0,min(1,(t-10)/13));D['deck_L']=at(DL,rot('Z',900*smoothstep(10,29,t)))
  for i in(1,2):D['eq_%d'%i]=at((0,-.232,.048),scl(1,1,.90+.55*pr+.10*sin(t*1.7+i)))
  D['fish_root']=I4;return fishy(D,at(DL+Z*.04,rot('X',360*u)@rot('Z',180*u if u<1 else 180),Z*.34*4*u*(1-u))@at(DL,rot('Z',180*(smoothstep(23,29,t)))),26*sin(t*2)*(1 if 0<u<1 else 0))
 clip(rig,'DJBooth_Groove',49,lambda f:move(rig,play(f)),1);clip(rig,'DJBooth_Drop',30,lambda f:move(rig,drop(f)),1);rest(rig);return root
KEEP=('head','afro','arm.L','arm.R','dj_head','dj_afro','s1','lids','jaw');LODS={'MegaBass_Mesh':(.32,.11),'DiscoStar_Mesh':(.28,.09),'DJBooth_Mesh':(.32,.13),'DJBooth_RoofArms':(.4,.2),'DiscoStar_Beams':(.67,.34),**{'DanceTile_%d'%(i+1):(.99,.45) for i in range(5)},**{'DanceShaft_%d'%(i+1):(8,8) for i in range(5)}}
def build_dance_floor(layout=True):
 for n,fn,p in(('01 The bass',bass,(0,0,0)),('02 The disco star',star_,(14,0,6)),('03 Tiles',tiles,(0,14,0)),('04 DJ booth',booth,(-8,0,0))):
  collection(n);r=fn()
  if layout:r.location=p
