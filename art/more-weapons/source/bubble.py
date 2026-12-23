# Bubble blower. A pufferfish has the best lungs on the beach, so he plays the tuba, and the tuba is full of soap.
# Every bubble carries a THIS WAY UP sticker. The surfer inside it is always upside down.
RB=1.3
def arcs(b,R_):
 # painted highlights and soap colours lying on the skin of the bubble
 def P(az,el):a,e=radians(az),radians(el);return V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*R_
 def stroke(q,w,sw):
  p=catmull([P(*x) for x in q],4);n=len(p);k=len(b.v)
  for i,c in enumerate(p):
   e=(p[min(i+1,n-1)]-p[max(i-1,0)]).normalized();u=c.normalized();s=e.cross(u);t=i/(n-1);ww=w*1.45*sin(pi*min(1,max(0,.06+.9*t)))**.6;b.vt(c*1.004+s*ww);b.vt(c*1.004-s*ww)
  f0=len(b.f)
  for i in range(n-1):b.fc([k+2*i,k+2*i+1,k+2*i+3,k+2*i+2],sw)
  b.close(k,f0,P(*q[len(q)//2]))
 stroke([(-68,18),(-58,42),(-34,60),(0,68)],.075,'white');stroke([(-74,-4),(-73,4)],.06,'white');stroke([(62,-38),(44,-52),(16,-60)],.045,'white')
 stroke([(150,20),(176,40),(210,52)],.07,'white');stroke([(224,30),(228,18)],.05,'white')
 stroke([(75,20),(64,44),(36,62)],.028,'pink');stroke([(82,12),(73,38),(46,59)],.022,'yellow');stroke([(-80,-22),(-62,-44),(-30,-60)],.030,'aqua');stroke([(-88,-16),(-72,-41),(-40,-60)],.022,'pink')
 stroke([(120,-25),(150,-48),(190,-56)],.032,'aqua');stroke([(250,-10),(236,-34),(205,-50)],.026,'yellow')
def bubble():
 root=empty('Bubble');mid=empty('Bubble_Body',root,(0,0,RB));b=B();b.mat='glass';b.ball((0,0,0),RB,'film',30,18,uv=lambda u,v:(u,v));b.mat='paint';arcs(b,RB);sh=b.make('Bubble_Shell',mid,sharp=180)
 b=B();n,m=9,8;G=[]
 for j in range(m+1):G.append([])
 v0,f0=0,0
 for j in range(m+1):
  for i in range(n+1):
   x,z=(i/n-.5)*.86,(j/m-.5)*.86;c=.012 if not(0<i<n and 0<j<m) else 0;p=V((x,-sqrt(RB*RB-x*x-z*z),z)).normalized()*(RB*1.012)
   if i==n and j==m:p=p*1.05+Z*-.06+X*-.05     # one corner is coming off
   G[j].append(b.vt(p-V((0,-RB,0))))
 for j in range(m):
  for i in range(n):b.fc([G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]],'sticker',[(i/n,j/m),((i+1)/n,j/m),((i+1)/n,(j+1)/m),(i/n,(j+1)/m)])
 b.close(0,0,-Y);st=b.make('Bubble_Sticker',mid,sharp=180);aimst=lambda:(st.__setattr__('location',(M_@V((0,-RB,0)))),st.__setattr__('rotation_euler',M_.to_euler()))
 M_=E3(-26,0,30);st.location=M_@V((0,-RB,0));st.rotation_euler=M_.to_euler();S0=(st.location.copy(),st.rotation_euler.copy())
 # what is left when it pops
 b=B();q=random.Random(4)
 for i in range(16):
  z=1-2*(i+.5)/16;a=i*2.4;d=V((sqrt(1-z*z)*sin(a),sqrt(1-z*z)*cos(a),z));l=q.uniform(.35,.6);p=d*RB*.92;b.tube([p,p+d*l*.45,p+d*l*.85,p+d*l],[.075,.06,.04,0],('aqua','foam','pink','white')[i%4],6)
  for k in range(2):e=(d+V([q.gauss(0,.22) for _ in range(3)])).normalized();b.ball(e*RB*q.uniform(1.15,1.6),q.uniform(.035,.085),('white','aqua','foam')[(i+k)%3],6,4)
 bu=b.make('Bubble_Burst',mid);parts=[mid,sh,st,bu]
 for o in parts:o.rotation_mode='XYZ'
 empty('Bubble_Catch',mid,(0,0,0),(0,0,0),.4,'ARROWS')
 def base():
  mid.location=(0,0,RB);mid.rotation_euler=(0,0,0);mid.scale=sh.scale=st.scale=(1,1,1);bu.scale=(.001,)*3;sh.location=bu.location=(0,0,0);sh.rotation_euler=bu.rotation_euler=(0,0,0);st.location,st.rotation_euler=S0[0].copy(),S0[1].copy()
 def pop(f):
  base();t=f-1;sh.scale=(ease([(0,1),(2,1.12),(3,.001),(24,.001)],t),)*3 if t!=0 else (1,1,1);bu.scale=(ease([(0,.001),(2,.001),(3,.85),(6,1.15),(11,.001),(24,.001)],t),)*3
  # the sticker outlives the bubble and flutters down
  k=max(0,t-2)/22;st.location=S0[0]+V((.35*sin(k*9),-.3*k,-1.75*k*k-.2*k));st.rotation_euler=(S0[1].x-1.2*k+.7*sin(k*11),S0[1].y+.8*sin(k*9),S0[1].z+2.4*k);z=ease([(0,1),(19,1),(24,.001)],t);st.scale=(z,)*3
 def wob(f):
  a=tau*(f-1)/48;base();q=.055*sin(2*a);sh.scale=(1+q,1+.05*sin(2*a+2),1-q);mid.rotation_euler=(radians(7*sin(a)),radians(9*sin(a+1.2)),radians(12*sin(a)));mid.location.z=RB+.09*sin(a);w=S0[0].normalized();st.location=S0[0]*(1+.05*sin(2*a+1)*.6)
 def grow(f):
  # out of the tuba: small, long and wobbly, then round
  t=f-1;wob(1);k=ease([(0,.18),(6,.62),(11,1.12),(15,.94),(20,1)],t);mid.scale=(k,)*3;q=.24*sin(t*1.1)*max(0,1-t/20);sh.scale=(1-q,1-q,1+q);r=wob_=1;mid.location.z=RB*k if k<1 else RB
  if t==20:wob(1)
 def strain(f):
  # for the tower breaker, at size 1.5: sags like a wet sack, scrapes along, and cannot get him higher than this
  a=tau*(f-1)/48;base();h=max(0,sin(a));q=.045*sin(4*a)*(1-h);sh.scale=(1.13+q,1.13-q,.87+.07*h);sh.location=(0,0,.02);mid.location.z=RB*(.87+.07*h)+.11*h-.03;mid.rotation_euler=(radians(3*sin(a)),radians(4*sin(a+1.2)),radians(6*sin(a)));w=S0[0].normalized();st.location=V((S0[0].x*1.12,S0[0].y*1.12,S0[0].z*.90))
 clip(parts,'Bubble_Strain',49,strain,2);clip(parts,'Bubble_Pop',25,pop,1);clip(parts,'Bubble_Grow',21,grow,1);clip(parts,'Bubble_Float',49,wob,2);return root
# ------------------------------------------------------------------ pufferfish on tuba
def tuba():
 cb=empty('Tuba');cb['socket']='front fender, right';b=B()
 b.prism([(p.x,p.y) for p in catmull([(-.24,-.20,0),(.24,-.20,0),(.22,.20,0),(.13,.50,0),(-.13,.50,0),(-.22,.20,0)],3,True)],.045,'navy','navy',.012,T((0,0,.022)))
 for x,y in((-.19,-.13),(.19,-.13),(-.10,.43),(.10,.43)):b.ball((x,y,.046),.02,'gold',6,3)
 b.lathe([(.10,.03),(.11,.06),(.07,.09)],'teal',14)
 # big bow and leadpipe
 b.tube([(.235,0,.56),(.24,0,.36),(.215,0,.21),(.10,0,.115),(-.06,0,.115),(-.17,0,.21),(-.185,-.005,.36),(-.15,-.02,.50),(-.09,-.045,.60)],[.036,.040,.048,.058,.066,.074,.082,.090,.100],'gold',14,sm=3)
 b.tube([(.235,0,.54),(.225,.04,.62),(.15,.12,.635),(.05,.155,.56),(0,.15,.47),(0,.18,.455)],[.030,.028,.026,.024,.024,.026],'gold',9,sm=3)
 b.lathe([(.022,0),(.026,.02),(.045,.05),(.052,.07),(.046,.075)],'chrome',14,aim((0,.165,.455),Y))
 b.tube([V((.045+.115*cos(tau*i/18),-.03,.32+.155*sin(tau*i/18))) for i in range(18)],.030,'brass',8,closed=True)
 for i,x in enumerate((-.045,.045,.135)):
  b.lathe([(.034,.20),(.036,.22),(.036,.44),(.030,.46)],'chrome',12,T((x,-.095,0)));b.lathe([(.040,.27),(.040,.29)],'gold',12,T((x,-.095,0)));b.lathe([(.012,.45),(.012,.50+.02*(i%2)),(.034,.50+.02*(i%2)),(.030,.53+.02*(i%2)),(0,.535+.02*(i%2))],['chrome','coral','coral','coral'],12,T((x,-.095,0)))
 b.box((.30,.03,.035),'brass',.01,T((.045,-.05,.30)));b.box((.30,.03,.035),'brass',.01,T((.045,-.05,.40)))
 # his little stool
 b.lathe([(.05,.03),(.03,.07),(.028,.20)],'teal',12,T((0,.345,0)));b.lathe([(.0,.215),(.10,.21),(.125,.235),(.115,.262),(.0,.27)],'coral',18,T((0,.345,0)))
 b.make('Tuba_Horn',cb)
 # only for the second place: two arms that reach the roof bar
 b=B()
 for y in(-.12,.26):b.tube([(.10,y,-.012),(-.33,y,-.012)],.022,'steel',8,ends=True);b.ring((0,0,0),.045,.02,'chrome',12,6,M=frame(X,Z,-Y,(-.355,y,-.012)))
 b.make('Tuba_RoofArms',cb)
 # bell, with a bubble wand ring and suds; its own piece, so it can bulge
 b=B();BD=V((.10,-.13,.42)).normalized();b.lathe([(.098,-.02),(.104,.05),(.125,.12),(.170,.18),(.240,.215),(.292,.225),(.296,.24),(.285,.25),(.23,.235),(.15,.19),(.10,.12),(.0,.10)],['gold']*7+['brass']*4,24,aim((0,0,0),BD))
 F_=aim((0,0,0),BD);b.ring((0,0,0),.288,.026,'coral',24,7,M=F_@T((0,0,.240)))
 for i in range(24):
  if i%2:b.box((.03,.035,.03),'coral',.008,F_@T((.316*cos(tau*i/24),.316*sin(tau*i/24),.24),(0,0,360*i/24)),1)
 q=random.Random(3)
 for i in range(15):a=i*2.4;r=.052*sqrt(i);k=q.uniform(.06,.085);b.ball(F_@V((r*cos(a),r*sin(a),.262+.03*q.random()-.5*r*r)),k,'white' if i%3 else 'foam',9,6)
 for a,l in((.4,.07),(2.4,.10),(4.3,.06)):
  p=F_@V((.30*cos(a),.30*sin(a),.24));b.tube([p,p+V((.02*cos(a),.02*sin(a),-l*.6)),p+V((.015*cos(a),.015*sin(a),-l))],[.034,.036,.030],'white',8,sm=2,ends=True)
 b.disc(F_@V((0,-.168,.118)),(F_.to_3x3()@V((0,-1,-.75))),.085,'five',18,bulge=.012)
 bell=b.make('Tuba_Bell',cb);bell.location=(-.075,-.055,.625)
 b=B();b.mat='glass';b.ball((0,0,.0),.30,'film',20,12,uv=lambda u,v:(u,v));b.mat='paint'
 k0=len(b.v);arcs(b,.30);bb=b.make('Tuba_NewBubble',cb,sharp=180);BP=V((-.075,-.055,.625))+BD*.36;bb.location=BP
 # the fish. Pivot at the lips, body behind them
 b=B();r=.178;c=V((0,.205,.02));b.ball(c,(r,r*1.08,r*.98),'spots',22,14,uv=lambda u,v:(u,v),phase=11)
 for i in range(34):
  z=-.72+1.55*(i+.5)/34;a=i*2.4;d=V((sqrt(1-z*z)*sin(a),sqrt(1-z*z)*cos(a),z))
  if d.y<-.55 or (abs(d.x)>.5 and d.y<-.15 and z>0):continue
  b.lathe([(.017,0),(.010,.022),(0,.052)],'cream' if z<.15 else 'yellow',6,aim(c+V((d.x*r,d.y*r*1.08,d.z*r*.98))*.98,d))
 b.lathe([(.030,-.012),(.052,-.004),(.060,.018),(.052,.040),(.03,.045)],'coral',14,aim((0,0,0),Y))
 for s in(-1,1):
  b.ball((s*.082,.085,-.035),(.075,.07,.065),'pufferlt',10,7);e=V((s*.105,.095,.105));d=(s*.66,-.72,.30);b.eye(e,(.070,.078),d,look=(-.20*s,-.18),art='eye',n=16,flat=.75);0
  b.tube([(s*.045,.055,.205),(s*.10,.045,.222),(s*.155,.075,.205)],[(.012,.014),(.018,.020),(.008,.008)],'brown',7,sm=2,ends=True)
 b.prism([(.13,.16),(.18,.275),(.25,.30),(.30,.27),(.31,.14)],.028,'orange','orange',.008,SIDE())
 pf=b.make('Tuba_Puffer',cb);PL=V((0,.238,.455));pf.location=PL
 tail=[]
 b=B();b.prism([(0,-.03),(.06,-.05),(.17,-.13),(.20,-.10),(.165,0),(.20,.11),(.17,.14),(.06,.05),(0,.03)],.035,'orange','coral',.01,SIDE());t_=b.make('Tuba_Tail',pf);t_.location=(0,.385,.02)
 fins=[]
 for s in(-1,1):
  b=B();b.prism([(0,-.035),(.09,-.07),(.135,-.03),(.13,.03),(.09,.065),(0,.035)],.025,'orange','coral',.008,frame(X*s,Z,Y*-s) if s>0 else frame(-X,Z,Y));f_=b.make('Tuba_Fin_'+('L' if s>0 else 'R'),pf);f_.location=(s*.168,.20,-.02);fins.append(f_)
 parts=[pf,t_,*fins,bell,bb]
 for o in parts:o.rotation_mode='XYZ'
 def set_(k,bk,bub,a,puff=0):
  pf.scale=(k*(1+puff*.04),k,k*(1-puff*.04));pf.location=PL;pf.rotation_euler=(0,0,0);t_.rotation_euler=(0,0,radians(26*sin(a)));[f_.__setattr__('rotation_euler',(0,radians((18*sin(a+1)+10)*(-1 if i==0 else 1)),radians(12*(1 if i==0 else -1)))) for i,f_ in enumerate(fins)];bell.scale=(bk,)*3;bb.scale=(max(.001,bub),)*3
 def blow(f):
  # breathes in until he is twice the fish, empties himself into the tuba, a bubble comes off the bell
  t=f-1;k=ease([(0,1),(3,.94),(9,1.32),(11,1.36),(14,.88),(17,.93),(20,1.04),(24,1)],t);bk=ease([(0,1),(10,.96),(13,1.20),(16,.95),(19,1.04),(24,1)],t);bub=ease([(0,.0),(11,.0),(14,.75),(16,1.08),(17,1),(18,.001),(24,.001)],t);set_(k,bk,bub,tau*t/6 if t<18 else tau*t/12,0)
  j=max(0,1-abs(t-10)/3);pf.rotation_euler.y=radians(5*j*sin(t*4));pf.rotation_euler.x=radians(ease([(0,0),(9,-9),(14,7),(24,0)],t));bb.location=BP+BD*.10*max(0,bub-.7)
 def idle(f):a=tau*(f-1)/48;set_(1+.035*sin(2*a),1,.0,2*a);bb.location=BP
 clip(parts,'Tuba_Blow',25,blow,1);clip(parts,'Tuba_Idle',49,idle,2);return cb
SPOTS={'Tuba':[((-.76,-1.24,1.165),32,'Right front fender'),((-.80,.26,2.0),180,'Right edge of the roof')]}
INSPECT={'Tuba':(3.2,0,0)}
FILE='bubble-blower';LOOPS=('Bubble_Strain','Bubble_Float','Tuba_Idle');LIMIT={}
def build():
 collection('Bubble blower');return [bubble(),tuba()]
def icon_scene():
 # made for 64 pixels: big upside-down head, deep blue behind him, and a sticker that is only arrows
 with bpy.data.libraries.load(ROOT+'/surfer-actions.blend') as (a,b):b.objects=[n for n in a.objects if n.startswith(('Kip','surfer'))]
 for o in b.objects:COL.objects.link(o)
 for o in b.objects:
  for t in (o.animation_data.nla_tracks if o.animation_data else ()):t.mute=t.name!='Surfer_Bubble'
 bpy.context.scene.frame_set(7);arm=next(o for o in b.objects if o.type=='ARMATURE');arm.pose.bones['head'].scale=(1.5,)*3
 for h in('hand.L','hand.R','foot.L','foot.R'):arm.pose.bones[h].scale=(1.35,)*3
 bpy.context.view_layer.update();k=next(o for o in b.objects if o.type=='MESH');me=bpy.data.meshes.new_from_object(k.evaluated_get(bpy.context.evaluated_depsgraph_get()));me.transform(T((-.16,0,.24),(0,0,10),1.06));q=bpy.data.objects.new('icon surfer',me);COL.objects.link(q)
 w=B();w.disc((0,1.45,0),-Y,RB*1.09,'aqua',48);w.ring((0,0,0),RB*1.06,.055,'white',48,8,M=FRONT((0,1.35,0)));w=w.make('icon wall')
 g=B()
 for P,r in(([(-1.08,-1.5,.30),(-.95,-1.5,.60),(-.72,-1.5,.86)],.085),([(-1.13,-1.5,.0),(-1.13,-1.5,.05)],.08),([(1.02,-1.5,-.42),(.90,-1.5,-.66),(.70,-1.5,-.86)],.07)):g.tube(P,r,'white',9,sm=3,ends=True)
 with g.on(T((.70,-1.55,.62),(0,14,0))@FRONT()):
  g.box((1.0,1.0,.06),'coral',.05);g.box((.84,.84,.09),'cream',.04)
  for s_ in(-1,1):g.prism([(s_*.20+x*.92,y*.92) for x,y in((-.07,-.34),(.07,-.34),(.07,.02),(.185,.02),(0,.36),(-.185,.02),(-.07,.02))],.13,'red','red',.015)
 g=g.make('icon front');show([q,w,g]);return [q,w,g],0,0
