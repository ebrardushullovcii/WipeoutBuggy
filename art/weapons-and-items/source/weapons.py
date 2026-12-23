# The six car weapons: what flies, swims and rolls, plus the part each one bolts onto the buggy.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/kit.py').read())
rnd=random.Random(12)
def drop(b,p,r,sw='foam',n=7,l=5,s=1.3):b.ball(p,(r,r,r*s),sw,n,l)
# ------------------------------------------------------------------ wave section shared with the mini wave
CURL=[(-.66,0),(-.43,.13),(-.28,.36),(-.15,.66),(.04,.92),(.26,1.02),(.48,.97),(.64,.83),(.69,.66),(.58,.73),(.44,.73),(.30,.62),(.21,.45),(.23,.28),(.36,.14),(.62,.05),(1.05,0)]
HUMP=[(-.62,0),(-.43,.16),(-.30,.40),(-.18,.72),(-.02,.90),(.14,.99),(.28,1.0),(.38,.94),(.43,.85),(.45,.76),(.46,.66),(.47,.55),(.49,.43),(.53,.30),(.61,.17),(.76,.06),(1.05,0)]
VV=[0,.13,.27,.42,.57,.70,.82,.92,1,.93,.84,.72,.58,.44,.30,.15,.0]
def wave(b,path,H,C,WD,seg,claws,uscale=.17,endcap=1,rm=1,seam=False):
 # path(s) -> point; H height, C curl amount, WD width multiplier; outward is to the left of travel along s
 S=[i/seg for i in range(seg+1)];P=[path(s) for s in S];G=[];L=0;U=[]
 b.mat='water';v0,f0=len(b.v),len(b.f)
 def frm(s):
  e=.004;a=path(max(0,s-e));c=path(min(1,s+e));t=(c-a).normalized();o=V((t.y,-t.x,0));k=smoothstep(0,.09,s) if seam else 1;return path(s),(o*k+V((0,-1,0))*(1-k)).normalized()
 def sec(s,j,k=1.0):
  p,o=frm(s);h=H(s);c=C(s);x=CURL[j][0]*c+HUMP[j][0]*(1-c);z=CURL[j][1]*c+HUMP[j][1]*(1-c);return p+o*(x*h*WD(s))*k+Z*z*h
 for i,s in enumerate(S):
  if i:L+=(P[i]-P[i-1]).length
  U.append(L*uscale);G.append([b.vt(sec(s,j)) for j in range(17)])
 for i in range(seg):
  for j in range(16):b.fc([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],'WATER',[(U[i],VV[j]),(U[i+1],VV[j]),(U[i+1],VV[j+1]),(U[i],VV[j+1])])
 caps=[(0,False)] if endcap==2 else []
 for i,flip in caps+[(seg,True)]:
  g=G[i];pts=[V((CURL[j][0]*C(S[i])+HUMP[j][0]*(1-C(S[i])),CURL[j][1]*C(S[i])+HUMP[j][1]*(1-C(S[i])),0)) for j in range(17)]
  for t in geometry.tessellate_polygon([pts]):
   q=[g[a] for a in t];uv=[(.1+.3*pts[a].x,.05+.55*pts[a].y) for a in t]
   a,c,d=[b.v[k] for k in q];n=(c-a).cross(d-a);w=(P[-1]-P[-2]) if flip else (P[0]-P[1])
   if n.dot(w)<0:q.reverse();uv.reverse()
   b.fc(q,'WATER',uv)
 b.close(v0,f0,None)
 b.mat='paint'
 # lumpy foam rolls: lip, crest shoulder, both feet
 def roll(j,r,off,n=6,m=2,lo=.0):
  q=[];rr=[]
  for i in range(seg*m//2+1):
   s=i/(seg*m//2)
   if s<lo:continue
   q.append(sec(s,j)+V(off)*H(s));rr.append(max(.018,r*H(s)**.6*(1+.42*sin(i*2.3)+.18*sin(i*4.1))))
  b.tube(q,rr,'foam',n,ends=True)
 roll(8,.10*rm,(0,0,.0),6,2);roll(5,.075*rm,(0,0,.0),6,2,.08);roll(15,.06*rm,(0,0,.0),5,2);roll(0,.075*rm,(0,0,.02),5,2)
 for i in range(int(claws*1.7)):
  s=.05+.93*i/(claws*1.7-1);h=H(s);p,o=frm(s);q=.10*h**.7*rm*(1+.45*sin(i*3.7));b.ball(sec(s,8)+o*q*.35+Z*h*(.03+.05*sin(i*2.1)),(q*1.15,q*1.15,q),'foam',6,4);b.ball(sec(s,4+i%3)+Z*q*.1,(q*1.0,q*1.0,q*.8),'foam',6,4)
 for i in range(claws):
  s=.16+.80*i/(claws-1);h=H(s);p,o=frm(s);tp=sec(s,8);k=(.8+.35*((i*7)%3)/2)*h
  t_=(sec(min(1,s+.02),8)-sec(s-.02,8)).normalized();b.tube([tp+Z*.05*h,tp+o*.05*k-Z*.03*k,tp+o*.06*k-Z*.14*k+t_*.03*k,tp-Z*.27*k+t_*.09*k],[.06*h*rm,.085*h*rm,.055*h*rm,0],'foam',7,sm=2)
 # the big hook drawn in foam on the open end
 for s_ in([1] if endcap==1 else [0,1]):
  b.tube([sec(s_,j) for j in range(0,16)],[(.05+.045*(CURL[j][1]))*(1+.28*sin(j*2.3))*H(s_)*rm for j in range(0,16)],'foam',6,ends=True)
 return sec,frm
def personal_wave():
 root=empty('PersonalWave')
 pts=catmull([(0,-3.05,0),(1.05,-2.78,0),(1.92,-2.0,0),(2.36,-.8,0),(2.62,.55,0),(2.86,1.95,0)],12);N=len(pts)-1
 def path(s):
  a=s*N;i=min(N-1,int(a));return pts[i].lerp(pts[i+1],a-i)
 H=lambda s:.62+1.20*smoothstep(.12,.70,s)-.12*smoothstep(.85,1,s);C=lambda s:smoothstep(.2,.6,s);WD=lambda s:.86
 for sd,tag in((1,'L'),(-1,'R')):
  b=B();sec,frm=wave(b,path,H,C,WD,26,9,seam=True)
  for k in range(15):
   s=rnd.uniform(.3,1);p,o=frm(s);h=H(s);b.mat='paint';drop(b,p+o*h*rnd.uniform(.55,1.25)+Z*h*rnd.uniform(.6,1.38),rnd.uniform(.035,.085),n=7,l=4)
  if sd<0:
   b.v=[V((-p.x,p.y,p.z)) for p in b.v];b.f=[f[::-1] for f in b.f];b.uv=[[r,u[::-1]] for r,u in b.uv]
  o_=b.make('Wave_'+tag,root,sharp=75)
  # two shape keys, a quarter turn apart, make one endlessly travelling swell
  sam=[(i/60,path(i/60)) for i in range(61)];o_.shape_key_add(name='Basis')
  for nm,fn in(('Swell_A',cos),('Swell_B',sin)):
   k_=o_.shape_key_add(name=nm);k_.slider_min=-1;k_.slider_max=1
   for i,v in enumerate(o_.data.vertices):
    q=V((abs(v.co.x),v.co.y,0));s,pp=min(sam,key=lambda a:(a[1]-q).length_squared);_,o=frm(s);w=fn(s*tau*2.5)*min(1,v.co.z/.5)*(.35+.65*s)
    d=o*.085*w+Z*.07*fn(s*tau*2.5+.9)*min(1,v.co.z/.4);k_.data[i].co=v.co+V((d.x*sd,d.y,d.z))
  kb=o_.data.shape_keys;act=bpy.data.actions.new('Wave_Roll | '+o_.name);kb.animation_data_create();kb.animation_data.action=act
  for f in range(1,26,2):
   t=tau*(f-1)/24
   for nm,fn in(('Swell_A',cos),('Swell_B',sin)):kb.key_blocks[nm].value=fn(t);kb.key_blocks[nm].keyframe_insert('value',frame=f)
  kb.animation_data.action=None;t=kb.animation_data.nla_tracks.new();t.name='Wave_Roll';t.strips.new('Wave_Roll',1,act)
  for i,s in enumerate((.47,.69,.91)):
   p,o=frm(s);h=H(s);q=p+o*h*.34+Z*h*1.03;e=empty('RideSpot_%s%d'%(tag,i+1),root,(q.x*sd,q.y,q.z),(0,0,0),.3,'SINGLE_ARROW')
   e.rotation_euler=(radians(14),radians(8*sd),radians(sd*32))
 # car part: a pair of giant bath taps on the sills
 for sd,tag in((1,'L'),(-1,'R')):
  b=B()
  with b.on(Matrix.Diagonal((sd,1,1,1))):
   b.box((.07,.52,.34),'navy',.03,T((.02,0,.02)));b.box((.05,.44,.26),'teal',.03,T((.06,0,.02)))
   for y in(-.18,.18):
    for z in(-.07,.11):b.ball((.09,y,z),.024,'chrome',6,4)
   b.lathe([(.17,0),(.17,.05),(.12,.08),(.105,.16)],'brass',14,aim((.07,0,.03),X))
   b.tube([(.16,0,.03),(.24,0,.05),(.29,0,.18),(.30,0,.52),(.36,0,.78),(.56,0,.88),(.77,0,.80),(.86,0,.60),(.87,0,.46)],[.10,.105,.105,.095,.095,.10,.105,.11,.115],'gold',12,sm=2)
   b.lathe([(.125,0),(.15,.03),(.15,.10),(.125,.13)],'brass',14,T((.87,0,.40)));b.lathe([(.115,.0),(.10,.03)],'aqua',14,T((.87,0,.385)))
   for y in(-1,1):b.tube([(.295,y*.05,.40),(.295,y*.30,.40)],.06,'brass',10)
  if sd<0:b.f=[f[::-1] for f in b.f];b.uv=[[r,u[::-1]] for r,u in b.uv]
  par=empty('WaveTap_'+tag,root,(sd*1.12,.02,.72));par['socket']='sill';o_=b.make('WaveTap_%s_Body'%tag,par)
  for y,c,nm in((-1,'red','Hot'),(1,'blue','Cold')):
   b=B()
   for i in range(4):
    t=tau*i/4+.4;b.tube([(0,0,0),(.13*cos(t),.13*sin(t),0)],[.034,.026],c,8);b.ball((.155*cos(t),.155*sin(t),0),.05,c,9,6)
   b.lathe([(.055,-.07),(.07,-.02),(.07,.03),(.05,.06)],'brass',12);b.disc((0,0,.062),Z,.05,c,12)
   h=b.make('WaveTap_%s_%s'%(tag,nm),par,(0,0,0));h.location=(sd*.295,y*.33,.40);h.rotation_euler=(radians(-90*y),0,0)
 return root
# ------------------------------------------------------------------ shark
def shark():
 root=empty('SharkPack')
 bones={'root':((0,0,0),(0,0,.25),None),'body':((0,-.25,0),(0,.05,0),'root'),'head':((0,-.35,.02),(0,-1.1,.05),'body'),'jaw':((0,-.38,-.06),(0,-1.05,-.1),'head'),'mid':((0,.15,0),(0,.65,0),'body'),'peduncle':((0,.65,0),(0,1.12,0),'mid'),'tail':((0,1.12,0),(0,1.6,0),'peduncle'),'fin.L':((.38,-.12,-.1),(.95,.3,-.2),'body'),'fin.R':((-.38,-.12,-.1),(-.95,.3,-.2),'body')}
 rig=armature('Shark',bones,root);b=B()
 rows=[(-1.36,0,0,0,.07),(-1.33,.13,.09,.05,.07),(-1.22,.28,.19,.09,.05),(-1.02,.40,.30,.10,.03),(-.76,.47,.40,.09,0),(-.50,.49,.455,.10,0),(-.27,.48,.465,.36,0),(.03,.45,.445,.38,0),(.38,.35,.37,.30,0),(.72,.225,.25,.20,.02),(1.0,.12,.155,.13,.03),(1.22,.075,.12,.09,.04)]
 wt=['head']*5+[{'head':.6,'body':.4},{'body':.9,'head':.1},{'body':.8,'mid':.2},{'mid':.85,'body':.15},{'mid':.5,'peduncle':.5},{'peduncle':.8,'tail':.2},{'peduncle':.5,'tail':.5}]
 def skin(i,j):
  if j in(6,7,8,9):return 'sharkdk'
  if j in(0,1,14,15):return 'mouth' if i<5 else 'belly'
  if j in(2,13):return 'gum' if i<5 else 'belly'
  return 'shark'
 b.loft([((0,y,z),X*max(a,0),Z*(1 if a else 0)) for y,a,t,d,z in rows],skin,16,ws=wt,ring=lambda i,a,d:(a,d*(rows[i][2] if d>0 else rows[i][3])))
 # lower jaw, an open scoop
 J=[(-.40,.45,.33),(-.62,.44,.30),(-.84,.40,.24),(-1.03,.31,.17),(-1.15,.17,.10),(-1.19,0,0)];b.bone='jaw'
 b.loft([((0,y,-.095),X*a,Z*(1 if a else 0)) for y,a,d in J],lambda i,j:'belly' if j in(0,1,2,11,12,13) else 'gum' if j in(3,10) else 'mouth',14,ring=lambda i,a,d:(a,d*(.015 if d>0 else J[i][2])))
 b.ball((0,-.72,-.075),(.2,.32,.05),'tongue',10,5)
 def lip(tab,y):
  for (y0,a0),(y1,a1) in zip(tab,tab[1:]):
   if y1<=y<=y0:t=(y0-y)/(y0-y1);return a0+(a1-a0)*t
 up=[(-.5,.485),(-.76,.468),(-1.02,.40),(-1.22,.28),(-1.33,.13)];lo=[(-.4,.45),(-.62,.44),(-.84,.40),(-1.03,.31),(-1.15,.17)]
 def tooth(p,h,d,o):b.lathe([(.062,0),(.045,h*.45),(0,h)],'tooth',5,aim(p,d,o))
 for sd in(-1,1):
  b.bone='head'
  for y,h in((-.60,.12),(-.76,.15),(-.92,.17),(-1.07,.18),(-1.20,.17),(-1.295,.14)):x=lip(up,y);tooth((sd*(x*.95),y+.02,-.035),h,(sd*.12,-.12,-1),(sd,0,0))
  b.bone='jaw'
  for y,h in((-.68,.12),(-.83,.14),(-.97,.15),(-1.08,.14)):x=lip(lo,y);tooth((sd*x*.93,y+.02,-.10),h,(sd*.12,-.1,1),(sd,0,0))
  b.bone='head'
  b.eye((sd*.335,-.80,.285),.165,(sd*.72,-.62,.50),look=(-.10*sd,-.05),art='eyemad');b.lid((sd*.335,-.80,.285),.165,(sd*.72,-.62,.50),Z,'sharkdk',.30,roll=26*sd)
  b.ball((sd*.12,-1.27,.145),(.03,.045,.02),'ink',6,4)
  b.bone='body'
  for i in range(3):
   y=-.30+.105*i;b.tube([(sd*.462,y,.18),(sd*(.492-.012*i),y-.03,.04),(sd*.462,y,-.12)],[0,.024,0],'ink',5,sm=2)
  b.bone='fin.'+('L' if sd>0 else 'R');P=[(.34,-.30),(.62,-.18),(.92,.08),(1.08,.36),(1.02,.42),(.78,.30),(.52,.22),(.34,.16)]
  b.prism([(x*sd,y) for x,y in P],.09,'shark','sharkdk',.028,T((0,0,-.13),(0,sd*14,0)))
 b.bone='body'
 b.prism([(-.34,.36),(-.20,.66),(.02,.98),(.24,1.17),(.36,1.20),(.38,1.10),(.31,.84),(.34,.58),(.46,.34)],.13,'shark','sharkdk',.04,SIDE())
 for sd in(-1,1):b.disc((sd*.069,.13,.71),(sd,0,0),.185,'five',16)
 b.ring((0,0,0),(.53,.52),.125,lambda i,j:'orange' if (i//3)%2 else 'cream',24,8,M=frame(X,Z,-Y,(0,-.30,.05)))
 b.bone='tail';b.prism([(1.10,.12),(1.30,.36),(1.56,.70),(1.68,.74),(1.66,.60),(1.52,.26),(1.48,.04),(1.58,-.24),(1.56,-.36),(1.44,-.33),(1.26,-.14),(1.10,-.05)],.10,'shark','sharkdk',.032,SIDE())
 m=b.make('Shark_Mesh',None,rig=rig)
 def swim(f):
  a=tau*(f-1)/24;rest(rig)
  shift(rig,'root',(0,0,.06+.05*sin(2*a)));turn(rig,'body',2.5*sin(2*a),4*sin(a),5*sin(a));turn(rig,'head',-4,0,-7*sin(a-.5));turn(rig,'jaw',6+4*sin(2*a),0,0)
  turn(rig,'mid',0,0,11*sin(a-1.1));turn(rig,'peduncle',0,0,17*sin(a-1.9));turn(rig,'tail',0,0,24*sin(a-2.6));turn(rig,'fin.L',0,8*sin(a),0);turn(rig,'fin.R',0,8*sin(a),0)
 clip(rig,'Shark_Swim',25,swim)
 K=[(1,0,-.35,0,2),(5,-.25,-.35,-12,4),(9,.35,-.6,34,52),(12,.72,-.95,30,58),(14,.80,-1.2,8,0),(16,.74,-1.3,2,14),(18,.60,-1.35,-6,0),(22,.02,-1.5,-24,6),(26,-.30,-1.5,-8,4),(30,0,-1.5,0,2)]
 def at(f,c):
  for p,q in zip(K,K[1:]):
   if p[0]<=f<=q[0]:t=smoothstep(p[0],q[0],f);return p[c]+(q[c]-p[c])*t
 def bite(f):
  rest(rig);shift(rig,'root',(0,at(f,2)+.35,at(f,1)));turn(rig,'root',-at(f,3),0,0);turn(rig,'jaw',at(f,4),0,0);turn(rig,'head',-at(f,4)*.35,0,0);w=sin(f*.55)
  turn(rig,'mid',0,0,10*w);turn(rig,'peduncle',at(f,3)*.35,0,14*w);turn(rig,'tail',at(f,3)*.4,0,18*w);turn(rig,'fin.L',0,-22*max(0,at(f,1)),0);turn(rig,'fin.R',0,22*max(0,at(f,1)),0)
 clip(rig,'Shark_Bite',30,bite,1);rest(rig)
 b=B();b.mat='water';n=34
 prof=[(.62,.0),(.74,.13),(.88,.20),(1.02,.10),(1.22,.045),(1.38,0)];vv=[.30,.75,1,.72,.5,.92];G=[]
 for r,z in prof:G.append([b.vt((r*cos(tau*i/n)*(.80+.035*sin(5*tau*i/n)+.02*sin(8*tau*i/n+1)),r*sin(tau*i/n)*(1.22+.045*cos(4*tau*i/n+.6)),z*(1+.35*sin(9*tau*i/n)))) for i in range(n)])
 for a in range(5):
  for i in range(n):j=(i+1)%n;b.fc([G[a][i],G[a+1][i],G[a+1][j],G[a][j]],'WATER',[(i/n*3,vv[a]),(i/n*3,vv[a+1]),((i+1)/n*3,vv[a+1]),((i+1)/n*3,vv[a])])
 b.close(0,0,Z);b.mat='paint'
 for i in range(11):
  t=-pi/2+.95+(tau-1.9)*i/10;p=V((.80*.80*cos(t),.80*1.22*sin(t),.12));o=V((cos(t),sin(t),0));h=.24+.14*((i*5)%3);b.tube([p,p+o*.10+Z*h*.7,p+o*.28+Z*h,p+o*.40+Z*h*.72],[.075,.06,.045,0],'foam' if i%2 else 'aqua',6,sm=2)
 b.make('Shark_Ripple',root)
 # car part: chum bucket on the tow hitch
 cb=empty('ChumBucket',root);b=B()
 b.tube([(0,-.30,-.02),(0,.02,-.02)],.045,'navy',8);b.box((.40,.34,.05),'navy',.02,T((0,.16,-.02)))
 b.lathe([(.165,.0),(.18,.02),(.20,.10)],'steel',18,T((0,.16,0)))
 b.lathe([(.20,.10),(.236,.32)],'chum',18,T((0,.16,0)),uv=lambda u,v:(u,v),cap=False,phase=0)
 b.lathe([(.236,.32),(.262,.33),(.262,.375),(.236,.385),(.225,.33),(.20,.30),(0,.30)],['steel','chrome','steel','steel','mouth','mouth'],18,T((0,.16,0)))
 b.tube([(.262,.16,.34),(.30,.22,.42),(.20,.36,.50),(0,.42,.53),(-.20,.36,.50),(-.30,.22,.42),(-.262,.16,.34)],.016,'chrome',6,sm=2);b.tube([(-.08,.40,.525),(.08,.40,.525)],.033,'coral',8,ends=True)
 for x,y,r,c,s in((-.09,.10,-14,'aqua',1),(.10,.13,16,'coral',.95),(.0,.24,4,'mint',1.1)):
  with b.at((x,y,.30),(0,r,r*3),s):
   b.tube([(0,0,-.08),(0,0,.08),(0,0,.20)],[(.10,.06),(.075,.045),(.03,.02)],c,8,sm=2)
   b.prism([(0,.17),(.12,.36),(.10,.38),(0,.30),(-.10,.38),(-.12,.36)],.03,c,c,.008,FRONT())
 b.ball((-.02,.05,.36),(.05,.05,.05),'white',8,5)
 b.make('ChumBucket_Mesh',cb);cb['socket']='tow hitch'
 return root
# ------------------------------------------------------------------ beach ball
def ballmesh(b,r,n=24,l=14):b.ball((0,0,0),r,'ball',n,l,uv=lambda u,v:(u,v),phase=n//2)
def beach_ball():
 root=empty('BeachBall');b=B();ballmesh(b,.5);b.lathe([(.035,.488),(.035,.515),(.018,.525)],'white',8,T(r=(150,0,0)))
 o=b.make('BeachBall_Ball',root,sharp=80)
 cb=empty('BeachBlaster',root);b=B()
 b.box((.56,.52,.07),'navy',.025,T((0,0,.035)));b.box((.44,.42,.30),'yellow',.07,T((0,0,.22)),3);b.box((.46,.12,.08),'navy',.02,T((0,.06,.22)))
 for x in(-.14,-.05,.05,.14):b.box((.045,.02,.12),'ink',.006,T((x,.212,.19)))
 b.disc((0,-.216,.24),-Y,.10,'dial',18);b.ring((0,0,0),.105,.016,'chrome',18,6,M=FRONT((0,-.213,.24)))
 b.lathe([(.11,.36),(.12,.42),(.15,.47),(.24,.55),(.31,.64),(.335,.66),(.325,.69),(.29,.67),(.21,.57),(.0,.52)],['chrome','coral','coral','cream','cream','coral','coral','ink','ink'],20)
 b.tube([(.22,.05,.18),(.34,.06,.17),(.38,.08,.30),(.30,.05,.42),(.14,.02,.46)],.035,'teal',8,sm=3)
 b.lathe([(.075,.05),(.075,.34),(.05,.36)],'teal',12,T((-.31,0,0)));b.ring((-.31,0,.33),.075,.014,'chrome',12,5);b.make('BeachBlaster_Body',cb)
 b=B();b.tube([(0,0,-.10),(0,0,.20)],.022,'chrome',8);b.tube([(0,-.11,.20),(0,.11,.20)],.036,'red',8,ends=True);p=b.make('BeachBlaster_Plunger',cb);p.location=(-.31,.0,.40)
 def pump(f):p.location.z=.40-.14*(1-cos(tau*(f-1)/12))/2
 clip(p,'Pump',13,pump,1);cb['socket']='roof, front'
 return root
# ------------------------------------------------------------------ coconut mortar
def coconut():
 root=empty('CoconutMortar');b=B()
 b.ball((0,0,0),(.27,.27,.285),lambda i,j:'cocolt' if (i*5+j*3)%7==0 else 'coco',18,11)
 for i in range(16):
  t=i*2.4;z=-.8+1.55*i/15;r=sqrt(max(0,1-z*z));p=V((r*cos(t),r*sin(t),z))*.262
  if p.y<-.10 and abs(p.x)<.2:continue
  d=V((-sin(t),cos(t),.5)).normalized();b.tube([p,p+p.normalized()*.035+d*.05,p+p.normalized()*.045+d*.13],[.02,.015,0],'cocolt',4)
 for sd in(-1,1):
  c=V((sd*.10,-.228,.075));b.eye(c,(.088,.098),(sd*.32,-1,.18),look=(-.12*sd,0),art='eyemad',rim='brown');b.lid(c,(.088,.098),(sd*.32,-1,.18),Z,'coco',.34,roll=24*sd)
 b.ball((0,-.255,-.075),(.075,.035,.06),'mouth',10,6);b.ball((0,-.277,-.10),(.04,.02,.022),'tongue',8,4)
 for sd in(-1,1):b.lathe([(.02,0),(0,.045)],'tooth',4,aim((sd*.03,-.278,-.035),(0,-.1,-1)))
 b.lathe([(.12,.245),(.13,.27),(.10,.30),(.06,.315)],'navy',12);b.lathe([(.055,.31),(.05,.36)],'steel',10)
 b.tube([(0,0,.34),(.02,.01,.42),(.09,.03,.48),(.15,.03,.47)],[.02,.018,.018,.018],'rope',6,sm=2)
 b.mat='glow'
 for i in range(3):b.prism(star(.085,.42,5,i),.02,'glowgold','orange',.004,T((.165,.03,.475),(40*i,60*i,0)))
 b.mat='paint';b.make('Coconut_Bomb',root)
 b=B()
 for s in(-1,1):
  with b.at((s*.33,0,.02),(0,s*20,s*24)):
   b.lathe([(.0,-.15),(.12,-.12),(.20,-.05),(.25,.03),(.27,.13)],'coco',14,cap=False)
   b.lathe([(.27,.128),(.262,.15),(.215,.15),(.19,.08),(.12,.0),(0,-.04)],['cocolt','flesh','flesh','white','white'],14,cap=False)
 b.make('Coconut_Halves',root)
 b=B();n=40
 for k,(r0,r1,c) in enumerate(((.98,1.16,'yellow'),(.90,.98,'navy'),(1.16,1.24,'navy'))):b.lathe([(r0,.0),(r0,.035),(r1,.035),(r1,0)],c,n,cap=False)
 for i in range(4):b.prism([(-.22,.86),(0,.42),(.22,.86),(.13,.86),(0,.62),(-.13,.86)],.04,'yellow','navy',.008,T((0,0,.02),(0,0,90*i)))
 b.make('Coconut_Target',root)
 cb=empty('Mortar',root);b=B();b.lathe([(.31,0),(.32,.04),(.28,.08),(.24,.10)],['navy','steel','navy'],20)
 for i in range(8):t=tau*i/8;b.ball((.285*cos(t),.285*sin(t),.078),.022,'gold',6,3)
 b.make('Mortar_Base',cb)
 b=B();b.lathe([(.21,0),(.21,.05),(.17,.07)],'teal',16)
 for x in(-1,1):b.prism([(-.17,.0),(.17,.0),(.10,.27),(.05,.32),(-.05,.32),(-.10,.27)],.06,'teal','navy',.014,SIDE((x*.265,0,.03)));b.lathe([(.05,-.05),(.05,.05),(.02,.06)],'gold',10,aim((x*.265,0,.26),(x,0,0)))
 yaw=b.make('Mortar_Turntable',cb);yaw.location=(0,0,.10)
 b=B()
 b.lathe([(0,-.27),(.12,-.25),(.19,-.17),(.21,-.05),(.20,.02),(.215,.05),(.20,.08),(.195,.30),(.215,.33),(.20,.36),(.205,.58),(.235,.62),(.25,.70),(.245,.73),(.185,.73),(.17,.60),(.165,.30),(0,.28)],['navy','navy','navy','bamboo','bamboo','bamboo','bamboo','bamboo','bamboo','coral','coral','cream','cream','ink','ink','ink','ink'],18)
 for z in(.13,.165,.20,.44,.475):b.ring((0,0,z),.213,.024,'rope',16,5)
 b.tube([(.16,.12,-.02),(.25,.18,.02),(.27,.22,.12)],.016,'rope',5,sm=2)
 tube=b.make('Mortar_Barrel',yaw);tube.location=(0,0,.26);tube.rotation_euler=(radians(24),0,0);cb['socket']='rear fender, left'
 def fire(f):
  k=max(0,1-abs(f-5)/3) if f<8 else 0;s=max(0,1-abs(f-3)/2);tube.scale=(1+.18*k-.07*s,1+.18*k-.07*s,1-.24*k+.10*s)
 clip(tube,'Mortar_Fire',16,fire,1)
 return root
# ------------------------------------------------------------------ rubber duck army
def ducky(b,full=True):
 if not full:
  b.ball((0,.02,.17),(.21,.28,.16),'duck',8,5);b.ball((0,-.10,.40),.15,'duck',8,5);b.ball((0,-.27,.37),(.07,.08,.03),'beak',6,3);[b.ball((s*.07,-.225,.44),.028,'ink',5,3) for s in(-1,1)];return
 b.loft([((0,y,z),X*a,Z) for y,a,t,d,z in((-.36,0,0,0,.25),(-.345,.12,.09,.10,.24),(-.27,.22,.15,.17,.22),(-.12,.29,.17,.20,.21),(.05,.305,.165,.205,.21),(.20,.255,.15,.17,.215),(.31,.16,.115,.10,.25),(.40,.075,.075,.055,.32),(.45,0,0,0,.40))],'duck',16,ring=lambda i,a,d:(a,d*([0,.09,.15,.17,.165,.15,.115,.075,0][i] if d>0 else [0,.10,.17,.20,.205,.17,.10,.055,0][i])))
 b.ball((0,-.15,.54),(.215,.21,.205),'duck',16,10)
 for s in(-1,1):
  b.tube([(s*.25,-.13,.25),(s*.325,.02,.29),(s*.32,.17,.32),(s*.29,.29,.39)],[(.05,.075),(.065,.115),(.05,.085),0],'yellow',8,sm=2)
  c=V((s*.088,-.322,.575));d=(s*.34,-1,.06);b.eye(c,(.072,.085),d,look=(-.12*s,-.05),art='eyemad');b.lid(c,(.072,.085),d,Z,'yellow',.40,roll=24*s)
 b.tube([(0,-.32,.485),(0,-.40,.49),(0,-.475,.475),(0,-.50,.465)],[(.10,.035),(.125,.034),(.10,.024),(.03,.01)],'beak',10,up=Z,sm=2);b.tube([(0,-.32,.45),(0,-.40,.445),(0,-.45,.44)],[(.085,.025),(.085,.022),(.02,.008)],'orange',8,up=Z)
 with b.at((0,-.105,.672),(-13,0,0)):
  b.ball((0,0,0),(.245,.25,.225),'olive',18,10,z0=.5);b.lathe([(.245,.0),(.285,-.02),(.288,.012),(.245,.04)],'olive',18,cap=False);b.ring((0,0,.045),.246,.013,'navy',18,4)
  b.prism(star(.075,.45),.024,'glowgold','navy',.005,FRONT()@T((0,.115,.222),(-24,0,0)))
 b.tube([(s*.215*cos(a),-.15-.02*sin(a),.66-.31*sin(a)) for s,a in((1,0),(1,.5),(1,1.0),(1,1.4),(-1,1.4),(-1,1.0),(-1,.5),(-1,0))],.013,'brown',5)
 with b.at((0,.20,.43),(-20,0,0)):
  for x,z in((-.075,0),(.075,0),(0,.115)):b.tube([(x,-.15,z),(x,.15,z)],.058,'red',9);[b.lathe([(.05,0),(.045,.012)],'cream',9,aim((x,e*.15,z),(0,e,0))) for e in(-1,1)]
  b.box((.29,.05,.215),'navy',.03,T((0,0,.045)));b.tube([(0,.15,.115),(0,.20,.17),(.03,.21,.24)],.013,'rope',5,sm=2);b.mat='glow';b.prism(star(.07,.42),.02,'glowgold','orange',.004,T((.035,.21,.26),(70,0,20)));b.mat='paint'
def ducks():
 root=empty('DuckArmy');b=B();ducky(b);d=b.make('Duck',root)
 def march(f):
  a=tau*(f-1)/16;d.rotation_euler=(radians(4*sin(2*a)),radians(13*sin(a)),radians(5*sin(a)));d.location=(.03*sin(a),0,.07*abs(sin(a)));q=.05*cos(2*a);d.scale=(1+q,1+q,1-q)
 clip(d,'Duck_March',17,march,1)
 cb=empty('DuckDispenser',root);b=B()
 b.lathe([(.27,0),(.28,.04),(.24,.08),(.20,.12),(.19,.30),(.23,.36),(.29,.39),(.30,.42),(.26,.45)],['navy','navy','coral','coral','coral','gold','gold','gold'],20)
 b.lathe([(.225,.905),(.25,.92),(.24,.965),(.13,1.02),(.05,1.03)],['gold','coral','coral','coral'],20);b.ball((0,0,1.06),.052,'gold',10,6)
 b.box((.20,.10,.15),'navy',.02,T((0,.20,.20)));b.box((.15,.09,.10),'ink',.01,T((0,.225,.20)));b.box((.18,.18,.03),'gold',.012,T((0,.29,.12),(-22,0,0)))
 for i,(x,y,z,r) in enumerate(((-.13,.03,.44,20),(.13,.05,.44,150),(0,-.14,.46,280),(0,.13,.50,190),(-.10,-.03,.62,70),(.11,-.02,.63,330),(0,.08,.72,200))):
  with b.at((x,y,z),(0,8*(i%3-1),r),.40):ducky(b,False)
 b.make('DuckDispenser_Body',cb)
 b=B();b.mat='glass';b.ball((0,0,.675),(.30,.30,.265),'glass',20,12);b.make('DuckDispenser_Globe',cb)
 b=B();b.lathe([(.05,0),(.05,.03),(.03,.05)],'chrome',10);b.tube([(0,0,.04),(.10,0,.05)],.018,'chrome',6);b.tube([(.10,0,.04),(.10,0,.12)],.028,'yellow',8,ends=True);c=b.make('DuckDispenser_Crank',cb);c.location=(.205,0,.21);c.rotation_euler=(0,radians(90),0)
 cb['socket']='rear fender, right'
 return root
# ------------------------------------------------------------------ boomerang surfboard
def board(b):
 P=catmull([(-1.02,.62,0),(-.80,.36,0),(-.44,.02,0),(-.17,-.17,0),(0,-.215,0),(.17,-.17,0),(.44,.02,0),(.80,.36,0),(1.02,.62,0)],3);n=len(P);L=[0]
 for a,c in zip(P,P[1:]):L.append(L[-1]+(c-a).length)
 rows=[]
 for i,p in enumerate(P):
  t=L[i]/L[-1];a=P[max(0,i-1)];c=P[min(n-1,i+1)];d=(c-a).normalized();o=V((-d.y,d.x,0));e=min(t,1-t)*2;w=.255*min(1,(e/.30))**.55*(1+.16*e**3) if e>0 else 0;rows.append((p+Z*.05*(1-e)**2,o*w,Z*(.058*min(1,(e/.2))**.5 if e>0 else 0)))
 b.loft(rows,'board',12,ring=lambda i,a,d:(a,d),k=.8,uv=lambda u,v:(L[min(n-1,round(v*(n-1)))]/L[-1],.5+.5*sin(tau*u)))
 # rubber rail
 for sg in(-1,1):b.tube([rows[i][0]+rows[i][1]*sg*.98 for i in range(1,n-1)],.024,'navy',6)
 for sd in(-1,1):
  for q,h in((.80,.20),(.62,.16)):
   i=round((.5+sd*q*.5)*(n-1));p=rows[i][0];d=(P[min(n-1,i+1)]-P[max(0,i-1)]).normalized()*sd
   b.prism([(-.10,0),(.10,0),(.17,h),(.09,h*.92)],.03,'coral','coral',.008,frame(d,-Z,d.cross(-Z),p-Z*.045))
def boomerang():
 root=empty('BoomerangBoard');b=B();board(b);o=b.make('Boomerang',root,sharp=60)
 def spin(f):o.rotation_euler=(0,0,-tau*(f-1)/12)
 clip(o,'Boomerang_Spin',13,spin,1)
 cb=empty('Catcher',root);b=B();b.lathe([(.20,0),(.21,.03),(.17,.06),(.10,.09)],['navy','navy','teal'],16)
 b.tube([(.075*cos(t*.72),.075*sin(t*.72),.07+.30*t/36) for t in range(37)],.021,'chrome',6);b.tube([(0,0,.06),(0,0,.36)],.03,'navy',8)
 b.make('Catcher_Spring',cb)
 b=B();b.lathe([(.10,0),(.16,.02),(.175,.06),(.165,.11),(.125,.13)],['coral','coral','cream','coral'],14)
 b.ball((0,-.02,.27),(.175,.105,.17),'white',14,9,k=.85)
 for x,r in((-.125,16),(0,0),(.125,-16)):b.tube([(x,-.055,.33),(x*1.25,-.125,.47),(x*1.32,-.09,.60),(x*1.30,.02,.63)],[.062,.066,.062,.054],'white',9,sm=2,ends=True)
 b.tube([(.10,.03,.18),(.15,.12,.28),(.07,.155,.40)],[.062,.066,.056],'white',9,sm=2,ends=True)
 for x in(-.06,0,.06):b.tube([(x,-.128,.20),(x*1.1,-.128,.29)],.011,'ink',5,ends=True)
 h=b.make('Catcher_Glove',cb);h.location=(0,0,.36);e=empty('Catcher_Grip',h,(0,.035,.43),(90,0,180),.15,'ARROWS')
 def throw(f):
  K=[(1,0),(5,38),(8,-52),(12,-30),(17,0)]
  for (a,x),(c,y) in zip(K,K[1:]):
   if a<=f<=c:h.rotation_euler.x=radians(x+(y-x)*smoothstep(a,c,f))
 clip(h,'Catcher_Throw',17,throw,1);cb['socket']='roof, rear'
 return root
CAR_SPOTS={'WaveTap_L':(1.12,.02,.72),'WaveTap_R':(-1.12,.02,.72),'ChumBucket':(0,1.98,.44),'BeachBlaster':(0,-.42,2.13),'Mortar':(.93,1.02,1.31),'DuckDispenser':(-.93,1.02,1.31),'Catcher':(0,1.0,2.24)}
LAYOUT={'01 Personal wave':(personal_wave,(0,0,0)),'02 Shark pack':(shark,(6.5,0,0)),'03 Beach ball':(beach_ball,(10,0,0)),'04 Coconut mortar':(coconut,(13,0,0)),'05 Rubber duck army':(ducks,(16.5,0,0)),'06 Boomerang surfboard':(boomerang,(20,0,0))}
# inside a weapon, parts are set side by side for inspection
SPREAD={'Shark_Ripple':(0,0,-.02),'ChumBucket':(1.5,-1.6,.03),'BeachBall_Ball':(0,0,.5),'BeachBlaster':(0,-1.6,0),'Coconut_Bomb':(0,0,.3),'Coconut_Halves':(0,1.5,0),'Coconut_Target':(0,-.0,0),'Mortar':(0,-1.7,0),'DuckDispenser':(0,-1.6,0),'Boomerang':(0,0,.5),'Catcher':(0,-1.6,0)}
def build_weapons(layout=True):
 out={}
 for n,(fn,p) in LAYOUT.items():
  collection(n);r=fn();out[n]=r
  if layout:
   r.location=p
   for o in COL.objects:
    if o.name in SPREAD:
     q=V(SPREAD[o.name])
     if o.animation_data and o.animation_data.nla_tracks:
      # keep animated parts at zero under a stand
      e=empty(o.name+'_Stand',o.parent,q);o.parent=e
     else:o.location=q
 return out
