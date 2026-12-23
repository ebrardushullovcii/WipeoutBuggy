# Fire trail. A bottle of BOTTOM BURNER hangs upside down over the exhaust, and on every boost a flip-flop smacks its bottom until it gives.
# The sauce is so hot that even the fire can't take it: every flame has its tongue out and fans its own mouth.
def flame_body(b,out,inn):
 b.mat='glow';wt=lambda z:{'root':1-smoothstep(.15,.5,z),'mid':smoothstep(.15,.5,z)*(1-smoothstep(.7,1.0,z)),'tip':smoothstep(.7,1.0,z)}
 P=[(0,0,0),(0,0,.14),(0,0,.36),(.0,.0,.60),(-.05,.02,.84),(-.02,.03,1.06),(.12,.03,1.24),(.17,.03,1.36)];r=[(.24,.24),(.36,.33),(.40,.36),(.33,.30),(.21,.20),(.12,.12),(.05,.05),0]
 b.tube(P,r,out,12,up=Y,sm=2,ws=[wt(p[2]) for p in P])
 for x,h,l,y in((-.30,.62,-.16,.05),(.31,.70,.14,.04),(-.10,.80,-.22,.18),(.16,.88,.20,.16)):
  Q=[(x*.8,y,.08),(x*1.18,y,.30),(x*1.12+l*.3,y,.30+h*.35),(x+l,y,.10+h)];b.tube(Q,[(.13,.12),(.16,.14),(.09,.08),0],out,7,up=Y,sm=2,ws=[wt(p[2]*.8) for p in Q])
 Q=[(0,-.16,.03),(0,-.20,.16),(0,-.215,.36),(0,-.17,.58),(-.02,-.10,.74),(-.02,-.05,.86)];b.tube(Q,[(.16,.13),(.27,.17),(.29,.18),(.20,.15),(.09,.08),0],inn,10,up=Y,sm=2,ws=[wt(p[2]) for p in Q]);b.mat='paint'
def flame(name,rig,out,inn):
 b=B();flame_body(b,out,inn);b.bone='mid'
 for s in(-1,1):
  c=V((s*.125,-.315,.57));b.eye(c,(.105,.115),(s*.28,-1,.10),look=(-.10*s,.12),art='eye',n=12,flat=.55,rim='maroon');b.tube([(s*.035,-.40,.735),(s*.13,-.405,.70),(s*.235,-.34,.625)],[(.016,.02),(.024,.028),(.01,.01)],'maroon',5,sm=1,ends=True)
 # mouth wide open, tongue all the way out
 b.ball((0,-.352,.315),(.135,.055,.105),'mouth',12,6);b.ring((0,0,0),(.135,.105),.020,'maroon',14,5,M=FRONT((0,-.372,.315)));b.box((.15,.03,.034),'tooth',.01,T((0,-.402,.392)),1)
 b.bone='tongue';b.tube([(0,-.36,.27),(0,-.47,.255),(0,-.53,.17),(.01,-.53,.05),(.01,-.55,.0)],[(.075,.022),(.082,.026),(.092,.028),(.085,.026),(.04,.015)],'tongue',8,up=Z,sm=2,ends=True)
 for s,n in((1,'hand.L'),(-1,'hand.R')):
  b.bone=n;b.mat='glow';b.tube([(s*.33,-.06,.36),(s*.47,-.20,.33),(s*.43,-.38,.38)],[.065,.055,.05],out,7,sm=2,ends=True);b.tube([(s*.43,-.38,.36),(s*.40,-.42,.50),(s*.37,-.44,.60)],[(.055,.025),(.085,.028),(.05,.018)],inn,7,up=V((0,1,0)),sm=1,ends=True);b.mat='paint'
 b.bone='sweat'
 for x,z in((-.37,.80),(.34,.86),(.44,.68)):b.lathe([(0,-.05),(.035,-.025),(.036,0),(.02,.035),(0,.07)],'aqua',6,T((x,-.18,z),(0,x*70,0)))
 return b.make(name,None,rig=rig,sharp=70)
def flames():
 root=empty('Flame');bones={'root':((0,0,0),(0,0,.15),None),'mid':((0,0,.30),(0,0,.6),'root'),'tip':((-.03,.02,.80),(0,.03,1.1),'mid'),'tongue':((0,-.36,.27),(0,-.50,.24),'mid'),'hand.L':((.33,-.06,.36),(.45,-.2,.34),'mid'),'hand.R':((-.33,-.06,.36),(-.45,-.2,.34),'mid'),'sweat':((0,0,.75),(0,0,.95),'mid')}
 rig=armature('Flame_Rig',bones,root);flame('Flame_Orange',rig,'flame','flamelt');bl=flame('Flame_Blue',rig,'bflame','bflamelt');bl.hide_render=False
 def dance(f,k=1):
  a=tau*(f-1)/24;D={};h=abs(sin(2*a));D['root']=about((0,0,0),E3(0,5*sin(a),0),Z*.05*h,1);D['mid']=D['root']@about((0,0,.28),E3(-5+3*sin(4*a),9*sin(a),8*sin(a+.4)));D['tip']=D['mid']@about((-.03,.02,.78),E3(12*sin(2*a),24*sin(2*a+.8),0))
  D['tongue']=D['mid']@about((0,-.36,.27),E3(9*sin(4*a),0,13*sin(2*a)))
  for s,n in((1,'hand.L'),(-1,'hand.R')):D[n]=D['mid']@about((s*.33,-.06,.36),E3(0,0,s*(-6+22*sin(6*a+(s<0)*1.6))))
  u=((f-1)/12)%1;D['sweat']=D['mid']@about((0,0,.72),k=max(.03,sin(pi*u))*1.05,off=(0,0,.24*u));return D
 absclip(rig,'Flame_Dance',25,dance)
 def pop(f,out=False):
  t=f-1;D=dance(1+t*(1 if not out else 1));k=ease([(0,.03),(5,1.22),(8,.92),(11,1.0),(12,1)],t) if not out else ease([(0,1),(3,1.12),(12,.03)],t);S_=about((0,0,0),k=k);return {n:S_@M for n,M in D.items()}
 absclip(rig,'Flame_Ignite',13,pop);absclip(rig,'Flame_Out',13,lambda f:pop(f,True))
 return root
def tile(name,par,out,inn):
 # four metres wide, two metres long, front and back edges match
 b=B();q=random.Random(12);n=16;m=8;w=lambda y:1.72+.13*sin(pi*y*2+.6)+.07*sin(pi*y*3+2)*0;G=[]
 def wd(y,s):return 1.70+.14*sin(pi*y+s)+.08*sin(2*pi*y+1.3*s)
 for k,(e,z,c) in enumerate(((.16,.012,'maroon'),(0,.03,'sauce'))):
  v0,f0=len(b.v),len(b.f);G=[]
  for j in range(n+1):
   y=-1+2*j/n;l,r=-wd(y,.7)-e,wd(y,2.9)+e;G.append([b.vt((l+(r-l)*i/m,y,z+(.0 if i in(0,m) else .012))) for i in range(m+1)])
  b.mat='glow' if c=='sauce' else 'paint'
  for j in range(n):
   for i in range(m):b.fc([G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]],'gauge' if c=='sauce' else c,[(i/m,j/n),((i+1)/m,j/n),((i+1)/m,(j+1)/n),(i/m,(j+1)/n)] if c=='sauce' else None)
  b.close(v0,f0,Z)
 b.mat='paint'
 for i in range(9):
  s=(-1,1)[i%2];y=-.85+1.7*((i*4)%9)/8;x=s*(wd(y,.7 if s<0 else 2.9)+.24+.18*q.random());r=q.uniform(.05,.12);b.ball((x,y,.015),(r,r*1.2,.03),'sauce',8,4)
 # peppers and seeds that came out with it
 for x,y,a in((-.9,.35,20),(.55,-.5,130),(1.15,.6,250)):
  with b.at((x,y,.075),(0,0,a)):b.tube([(-.20,0,0),(-.08,.02,.01),(.08,.0,.0),(.20,-.07,-.01),(.27,-.14,0)],[.045,.062,.055,.035,0],'red',8,sm=2,ends=False);b.tube([(-.20,0,0),(-.25,0,.02),(-.31,.02,.05)],[.05,.03,.018],'dino',6,ends=True)
 for i in range(14):b.ball((q.uniform(-1.4,1.4),q.uniform(-.9,.9),.045),(.035,.025,.014),'flamelt',5,3)
 b.mat='glow'
 # low flames along both edges and a few inside, no faces
 for i in range(16):
  y=-.94+1.88*(i//2)/7;s=(-1,1)[i%2];x=s*(wd(y,.7 if s<0 else 2.9)-.04) if i<16 else q.uniform(-1.1,1.1);h=.52+.42*((i*5)%7)/6;l=.10*sin(i*2.1);b.tube([(x,y,.01),(x,y,h*.35),(x+l*.6,y,h*.7),(x+l*1.6,y,h)],[(.14,.11),(.18,.14),(.10,.08),0],out,7,up=Y,sm=2);b.tube([(x-s*.02,y-.06,.02),(x-s*.02,y-.07,h*.28),(x+l*.4,y-.05,h*.6)],[(.09,.07),(.11,.09),0],inn,6,up=Y,sm=1)
 for i in range(7):x,y=-1.25+.42*i,(-.6,.15,.7,-.2,.45,-.75,.05)[i];h=.36+.12*(i%3);b.tube([(x,y,.02),(x,y,h*.4),(x+.08*sin(i*3),y,h)],[(.11,.09),(.13,.10),0],out if i%2 else inn,6,up=Y,sm=2)
 b.mat='paint';return b.make(name,par,sharp=70)
def trail():
 root=empty('Trail');a=tile('Trail_Orange',root,'flame','flamelt');c=tile('Trail_Blue',root,'bflame','bflamelt');c.location=(0,0,0);return root
def sauce():
 cb=empty('HotSauce');cb['socket']='over an exhaust';b=B()
 # origin: middle of the exhaust mouth, +Y is where the exhaust blows
 M=frame(X,Z,-Y);b.ring((0,0,0),.186,.022,'navy',24,7,M=M@T((0,0,.10)))
 for a in(45,135,225,315):b.box((.055,.06,.03),'rubber',.008,T((.160*cos(radians(a)),-.10,.160*sin(radians(a))),(0,90-a,0)))
 for s in(-1,1):b.box((.03,.06,.07),'navy',.008,T((s*.03,-.10,-.205)));b.lathe([(.018,-.055),(.018,.055)],'gold',6,aim((0,-.10,-.215),X))
 b.box((.075,.045,.76),'teal',.014,T((0,-.105,.55)));b.box((.10,.055,.06),'navy',.014,T((0,-.105,.20)));b.box((.10,.055,.06),'navy',.014,T((0,-.105,.91)))
 for z,r in((.405,.112),(.775,.142)):b.tube([(0,-.09,z),(0,.105-r,z)],.022,'navy',7);b.ring((0,.105,z),r,.014,'chrome',20,6)
 b.lathe([(.034,-.075),(.034,.075)],'chrome',10,aim((0,-.085,.95),X));b.tube([(.05*cos(t*1.2),0,.05*sin(t*1.2)) and V((-.055+.11*t/26,-.085+.046*cos(t*1.0),.95+.046*sin(t*1.0))) for t in range(27)],.010,'steel',5)
 b.make('HotSauce_Clamp',cb)
 # the bottle, upside down; pivot at the nozzle
 b=B();b.lathe([(0,-.005),(.018,0),(.030,.05),(.052,.062),(.058,.075),(.058,.125),(.050,.135)],'lime',14);b.lathe([(.040,.125),(.042,.175),(.064,.215),(.115,.265),(.130,.30)],'sauce',18,cap=False);b.lathe([(.130,.30),(.130,.565)],'label',24,cap=False,uv=lambda u,v:(1-u,1-v),phase=6);b.lathe([(.130,.565),(.130,.635),(.114,.66),(.06,.652),(0,.648)],'sauce',18)
 for z in(.302,.563):b.ring((0,0,z),.130,.007,'gold',20,5)
 bt=b.make('HotSauce_Bottle',cb);bt.location=(0,.105,.165)
 b=B();o=[(p.x,p.y) for p in catmull([(-.085,.0,0),(-.075,.14,0),(-.095,.29,0),(-.05,.40,0),(.03,.41,0),(.085,.32,0),(.07,.14,0),(.075,.0,0),(0,-.04,0)],2,True)]
 b.prism(o,.034,'yellow','coral',.009);b.prism([(x*.86,.185+(y-.185)*.88) for x,y in o],.012,'orange','orange',.003,T((0,0,.022)));[b.tube([(0,.30,.018),(s*.05,.24,.075),(s*.085,.13,.022)],.014,'teal',6,sm=2) for s in(-1,1)];b.box((.06,.07,.05),'navy',.012,T((0,-.02,0)))
 fl=b.make('HotSauce_FlipFlop',cb);fl.location=(0,-.085,.95);fl.rotation_mode='XYZ'
 b=B();b.lathe([(0,-.045),(.026,-.028),(.030,-.006),(.018,.022),(0,.055)],'sauce',9);dr=b.make('HotSauce_Drop',cb);dr.location=(0,.105,.15);parts=[bt,fl,dr]
 def put_(ang,sq,d,ds):
  fl.rotation_euler=(radians(ang),0,0);bt.scale=(1+sq*.7,1+sq*.7,1-sq);bt.location=(0,.105,.165);dr.location=(0,.105,.15-d);dr.scale=(max(.001,ds),)*3
 def slap(f):
  # smack, smack, smack: the blob only comes on the second beat, as always
  t=(f-1)%12;ang=ease([(0,50),(3,72),(5,-14),(6,-9),(8,16),(12,50)],t);sq=ease([(0,0),(4.5,0),(5.5,.17),(8,-.07),(10,.02),(12,0)],t);d=ease([(0,0),(5,0),(11,.30),(12,.30)],t);put_(ang,sq,d,ease([(0,.001),(5,.2),(7,1.25),(11,1.0),(12,.001)],t))
 def idle(f):a=tau*(f-1)/48;put_(50+3*sin(a),.012*sin(2*a),0,.35+.12*sin(a))
 clip(parts,'Sauce_Slap',13,slap,1);clip(parts,'Sauce_Idle',49,idle,2);return cb
SPOTS={'HotSauce':[((-.56,1.835,.78),0,'Right exhaust'),((.56,1.835,.78),0,'Left exhaust')]}
MOTO={'HotSauce':[((-.467,1.284,.962),(18,0,4.1),'Right burner'),((.467,1.284,.962),(18,0,-4.1),'Left burner')]}
INSPECT={'Trail':(4,0,0),'HotSauce':(-2,0,0)}
FILE='fire-trail';LOOPS=('Flame_Dance','Sauce_Idle','Sauce_Slap');LIMIT={}
def build():
 collection('Fire trail');return [flames(),trail(),sauce()]
def icon_scene():
 r=bpy.data.objects['Flame'];play('Flame_Dance');bpy.context.scene.frame_set(4);o=bpy.data.objects['Flame_Orange'];show([o]);return [o],10,6
