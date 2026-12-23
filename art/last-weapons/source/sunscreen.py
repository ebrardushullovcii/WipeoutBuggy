# Sunscreen slick. A vampire has booked a beach holiday. One ray of sun and he starts to smoke, so he pumps sunscreen like mad, and all of it lands on the road.
CO=T((0,.13,.05),(-13,0,0))                       # the coffin, leaned back like a deckchair
BOX_=[(-.150,0),(.150,0),(.262,.55),(.160,.82),(-.160,.82),(-.262,.55)]
GROW=1.24                                          # the whole part, so that you can read his face from the driver's seat
HD0=V((0,.0,.475))
PUMP=V((0,-.255,.425))                             # where both hands are. The spout sits here on every level
SH={-1:V((-.100,-.015,.420)),1:V((.100,-.015,.420))};EL={-1:V((-.165,-.125,.375)),1:V((.165,-.125,.375))};HA={-1:V((-.040,-.245,.485)),1:V((.040,-.245,.485))}
def bottle(b,n,r,z0,z1,fl=.80,seg=20):
 # an upright sunscreen bottle with the label of level n all the way round
 h=z1-z0;pr=[(r*.90,0),(r,.03),(r,.10*h),(r,.80*h),(r*.94,.88*h),(r*.62,.965*h),(r*.40,h)]
 b.loft([((0,0,z0+z),X*q,Y*q*fl) for q,z in pr[:3]],'white',seg);b.loft([((0,0,z0+z),X*q,Y*q*fl) for q,z in pr[3:]],'white',seg)
 # the front third of the wrap carries the whole label
 lab=lambda u,v:(min(1,max(0,(((u+.5)%1)-.26)/.48)),v)
 def uv(u,v):u=u if u<=1 else u-1;return (min(1,max(0,(u-.0)/.36+.5)) if u<.5 else min(1,max(0,(u-1)/.36+.5)),v)
 v0,f0=len(b.v),len(b.f);G=[[b.vt((r*1.012*sin(tau*j/seg),-r*fl*1.012*cos(tau*j/seg),z0+h*(.12+.66*i))) for j in range(seg)] for i in(0,1)]
 for j in range(seg):
  a,c=((j+seg//2)%seg-seg//2),((j+seg//2)%seg-seg//2)+1;q=[.5+a/(seg*.40),.5+c/(seg*.40)]
  b.fc([G[0][j],G[0][(j+1)%seg],G[1][(j+1)%seg],G[1][j]],'spf%d'%n if min(q)>=-.01 and max(q)<=1.01 else 'lotion',[(max(0,q[0]),0),(min(1,q[1]),0),(min(1,q[1]),1),(max(0,q[0]),1)] if min(q)>=-.01 and max(q)<=1.01 else None)
 b.close(v0,f0)
def count():
 # origin: middle of the base. Faces -Y, and the lotion leaves towards -Y
 root=empty('Coffin');low={}
 bones={'root':((0,.13,.02),(0,.13,.12),None),'coffin':((0,.13,.05),(0,.20,.35),'root'),'body':((0,.02,.17),(0,.02,.44),'root'),'head':((0,.0,.47),(0,.0,.75),'body'),'ears':((0,.02,.62),(0,.02,.70),'head'),'jaw':((0,-.10,.53),(0,-.16,.50),'head'),'cape':((0,.055,.44),(0,.09,.16),'body'),'lids':((0,-.09,.64),(0,-.15,.64),'head'),'brows':((0,-.11,.70),(0,-.16,.70),'head'),
  'shade':((0,.27,.62),(0,.20,1.10),'coffin'),'pump':((0,-.255,.40),(0,-.255,.48),'root')}
 for s,n in((-1,'R'),(1,'L')):bones['up.'+n]=(SH[s],EL[s],'body');bones['lo.'+n]=(EL[s],HA[s],'up.'+n)
 rig=armature('Count_Rig',bones,root);b=B();b.bone='root'
 # ---- coffin with red satin, gold trim and deckchair legs
 b.bone='coffin';b.on(CO);b.prism(BOX_,.030,'wooddk',None,.006,FRONT((0,.085,0)));b.prism([(x*.88,.05+z*.90) for x,z in BOX_],.030,'satin','red',.010,FRONT((0,.060,0)),art=('satin',-.24,.04,.24,.80))
 walls(b,BOX_,.17,.032,'wood',0,'gold',.013);b.ball((0,.020,.70),(.135,.045,.065),'cream',14,7,k=.8)
 for z in(.18,.50):
  for s in(-1,1):x=s*(.150+.112*z/.55+.020);b.tube([(x,-.05,z+.045),(x+s*.035,-.05,z+.04),(x+s*.035,-.05,z-.04),(x,-.05,z-.045)],.011,'brass',6,sm=2,ends=True)
 b.M=b.stack.pop()
 for s in(-1,1):b.tube([CO@V((s*.19,.10,.52)),(s*.23,.36,.035)],[.018,.018],'wood',7,ends=True);b.tube([CO@V((s*.13,.0,.02)),(s*.17,-.02,.03)],.020,'wood',7,ends=True)
 b.tube([(-.23,.355,.045),(.23,.355,.045)],.016,'wood',7,ends=True)
 # ---- parasol, black with bat wing edges, red underneath
 b.bone='shade';top=V((0,.19,1.09));ax=(top-V((0,.30,.20))).normalized();b.tube([(0,.32,.06),top],.015,'chrome',8);A=aim(top,ax,-Y);N=8
 b.on(A);v0,f0=len(b.v),len(b.f);rr=.385;C0=b.vt((0,0,.075));rows=[]
 for t,z in((.35,.058),(.70,.010),(1,-.070)):rows.append([b.vt((rr*t*(1 if i%4 or t<1 else 1.05)*(1-(.13*sin(pi*(i%4)/4) if t==1 else .03*sin(pi*(i%4)/4)))*sin(tau*i/32),-rr*t*(1 if i%4 or t<1 else 1.05)*(1-(.13*sin(pi*(i%4)/4) if t==1 else .03*sin(pi*(i%4)/4)))*cos(tau*i/32),z)) for i in range(32)])
 col=lambda i:'ink' if (i//4)%2 else 'navy'
 for i in range(32):
  j=(i+1)%32;b.fc([C0,rows[0][i],rows[0][j]],col(i))
  for a,c in zip(rows,rows[1:]):b.fc([a[i],c[i],c[j],a[j]],col(i))
 b.close(v0,f0,b.M.to_3x3()@Z);v0,f0=len(b.v),len(b.f);C1=b.vt((0,0,.055));low_=[[b.vt(b.M.inverted()@b.v[k]-V((0,0,.014))) for k in r] for r in rows]
 for i in range(32):
  j=(i+1)%32;b.fc([C1,low_[0][j],low_[0][i]],'red')
  for a,c in zip(low_,low_[1:]):b.fc([a[i],a[j],c[j],c[i]],'red')
 b.close(v0,f0,-(b.M.to_3x3()@Z));b.ball((0,0,.095),(.020,.020,.030),'gold',8,5)
 for i in range(8):a=tau*i/8;b.ball((rr*1.05*sin(a),-rr*1.05*cos(a),-.076),.014,'gold',6,4)
 b.M=b.stack.pop()
 # ---- the count: socks in sandals, bat trunks, a medal, and a lot of white on the nose
 b.bone='root'
 for s in(-1,1):
  b.tube([(s*.050,.03,.19),(s*.058,.035,.10)],[.034,.028],'vamp',9);b.tube([(s*.058,.035,.125),(s*.060,.035,.065),(s*.062,.005,.050)],[.033,.034,.036],'ink',9,sm=2,ends=True);b.ball((s*.064,-.045,.046),(.044,.070,.030),'ink',10,6)
  b.box((.092,.185,.018),'brown',.007,T((s*.064,-.020,.016)),1);b.tube([(s*.064-.045,-.040,.030),(s*.064,-.045,.082),(s*.064+.045,-.040,.030)],[(.020,.007)]*3,'orange',6,sm=2,up=Y)
 b.bone='body';b.ball((0,.018,.215),(.112,.098,.070),'bats',16,7,uv=lambda u,v:(u,v*.5));b.ball((0,.010,.330),(.112,.098,.125),'vamp',16,9);b.ring((0,.018,.250),(.106,.094),.013,'ink',18,6)
 b.tube([(-.070,-.060,.425),(-.045,-.094,.375),(0,-.105,.345),(.045,-.094,.375),(.070,-.060,.425)],.0075,'red',6,sm=2);b.disc((0,-.110,.330),(0,-1,.05),.030,'gold',12,bulge=.008);b.ball((0,-.116,.330),(.014,.008,.014),'red',8,5)
 for s in(-1,1):b.tube([(s*.030,-.084,.395),(s*.075,-.074,.300)],[(.012,.006),(.015,.006)],'lotion',6,ends=True) if s>0 else None
 for s,n in((-1,'R'),(1,'L')):
  b.bone='up.'+n;b.ball(SH[s],.036,'vamp',9,6);b.tube([SH[s],EL[s]],[.031,.027],'vamp',9,ends=True);b.bone='lo.'+n;b.tube([EL[s],HA[s]],[.027,.022],'vamp',9,ends=True);b.ball(HA[s]+V((0,-.012,.004)),(.036,.040,.028),'vamp',10,6)
  for k in(-1,0,1):h=HA[s]+V((k*.020,-.040,.004));b.ball(h,(.012,.018,.013),'vamp',6,4)
  b.tube([EL[s].lerp(HA[s],.35)+V((0,-.0,.028)),EL[s].lerp(HA[s],.72)+V((0,-.0,.024))],[(.013,.006)]*2,'lotion',6,ends=True)
 # cape with the big collar
 b.bone='cape';v0,f0=len(b.v),len(b.f);G=[]
 for i in range(7):
  t=i/6;w=.105+.115*t;G.append([b.vt((w*sin(radians(a)),.030+(.075+.050*t)*cos(radians(a))+.012*sin(a*.12+1)*t,.445-.335*t+(.028*abs(sin(radians(a*2.2))) if i==6 else 0))) for a in range(-100,101,20)])
 for i in range(6):
  for j in range(10):b.fc([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],'ink')
 b.close(v0,f0,Y);v0,f0=len(b.v),len(b.f);g=[[b.vt(b.v[k]+V((0,-.008,0))) for k in r] for r in G]
 for i in range(6):
  for j in range(10):b.fc([g[i][j],g[i][j+1],g[i+1][j+1],g[i+1][j]],'red')
 b.close(v0,f0,-Y)
 b.bone='body'
 for sw,o in(('ink',0),('red',-.010)):
  v0,f0=len(b.v),len(b.f);H=[]
  for i in range(4):
   t=i/3;H.append([b.vt(((.088+.105*t)*sin(radians(a)),.015+(.080+.070*t)*cos(radians(a))+o,.425+t*(.150+.075*abs(a)/125))) for a in range(-125,126,25)])
  for i in range(3):
   for j in range(10):b.fc([H[i][j],H[i+1][j],H[i+1][j+1],H[i][j+1]],sw)
  b.close(v0,f0,Y if o==0 else -Y)
 # head
 b.bone='head';c=V((0,-.005,.610));b.ball(c,(.150,.135,.142),'vamp',20,12);b.ball((0,-.020,.520),(.088,.090,.050),'vamp',14,7)
 b.ball((0,.022,.655),(.153,.138,.120),'hair',18,9,z0=.30);pk=[(0,-.052),(.030,.018),(.085,.030),(.128,-.010),(.128,.060),(-.128,.060),(-.128,-.010),(-.085,.030),(-.030,.018)]
 M=T((0,-.112,.715),(-38,0,0))@frame(X,Z,-Y);v0=len(b.v);b.prism(pk,.030,'hair',None,.006,M)
 for i in range(v0,len(b.v)):p=b.v[i];p.y+=max(0,(p.x/.15)**2)*.090
 for s in(-1,1):
  b.tube([(s*.035,-.09,.735),(s*.045,.0,.775),(s*.040,.10,.740)],[.010,.016,.010],'hair',6,sm=2,ends=True)
  b.eye(c+V((s*.058,-.118,.030)),(.045,.052),(s*.30,-1,.03),look=(-s*.05,-.04),art='eyevamp',n=16,flat=.60,rim='vampdk')
  b.ball(c+V((s*.108,-.088,-.032)),(.030,.018,.022),'nose' if 0 else 'vampdk',9,5)
  b.tube([(s*.075,-.122,.555),(s*.112,-.100,.572)],[(.011,.006)]*2,'lotion',6,ends=True)
 b.bone='ears'
 for s in(-1,1):b.tube([(s*.135,.0,.610),(s*.185,.012,.660),(s*.200,.018,.735)],[(.020,.038),(.016,.030),(.003,.004)],'vamp',9,sm=2,up=Y,ends=True);b.tube([(s*.150,-.014,.625),(s*.186,-.004,.665),(s*.195,.006,.705)],[(.008,.020),(.007,.017),(.002,.003)],'nose',7,sm=2,up=Y,ends=True)
 b.bone='head';b.tube([(0,-.128,.615),(0,-.180,.585),(0,-.196,.562)],[.024,.026,.016],'vamp',9,sm=2,ends=True);b.ball((0,-.186,.588),(.033,.028,.030),'lotion',11,7);b.tube([(0,-.168,.612),(0,-.150,.640)],[.018,.008],'lotion',8,ends=True)
 # mouth: a nervous grin with two fangs, with clear skin above it
 b.prism([(-.062,.012),(-.030,.004),(0,.001),(.030,.004),(.062,.012),(.045,-.022),(0,-.036),(-.045,-.022)],.020,'mouth',None,.004,T((0,-.118,.530),(8,0,0))@frame(X,Z,-Y))
 b.bone='jaw';b.ball((0,-.124,.504),(.028,.010,.010),'tongue',8,5);b.bone='head'
 for s in(-1,1):b.tube([(s*.036,-.130,.538),(s*.034,-.136,.506)],[.0105,.001],'tooth',6)
 b.bone='lids'
 for s in(-1,1):b.lid(c+V((s*.058,-.118,.030)),(.046,.053),(s*.30,-1,.03),(0,0,1),'vampdk',.62,flat=.66)
 b.bone='brows'
 for s in(-1,1):b.tube([(s*.020,-.150,.690),(s*.058,-.152,.712),(s*.108,-.118,.706)],[(.008,.011),(.011,.015),(.004,.005)],'hair',7,sm=2,ends=True)
 # a big head on a small count
 for i,w in enumerate(b.w):
  if w in('head','ears','lids','brows','jaw'):p=b.v[i];b.v[i]=HD0+(p-HD0)*1.20
 # ---- the pump head: collar, plunger, long spout
 b.bone='root';b.lathe([(.040,-.040),(.044,-.034),(.044,-.004),(.030,.004),(0,.004)],['white','teal','teal','white'],16,T(PUMP))
 b.bone='pump';p=PUMP;b.tube([p+V((0,0,-.02)),p+V((0,0,.045))],.012,'chrome',8);b.lathe([(0,.040),(.034,.040),(.040,.048),(.040,.066),(.030,.074),(0,.074)],'teal',16,T(p));b.tube([p+V((0,-.02,.056)),p+V((0,-.085,.056)),p+V((0,-.115,.038))],[(.020,.015),(.015,.012),(.011,.010)],'teal',8,sm=2,ends=True)
 b.ball(p+V((0,-.120,.030)),(.014,.014,.018),'lotion',8,5)
 b.make('Count_Mesh',None,rig=rig,sharp=58)
 # ---- what the pump stands on: bottles for level 1 to 4, on a bucket that gets lower, and the giant for level 5
 for n,(r,z) in enumerate(((.055,.225),(.075,.170),(.098,.110),(.125,.060)),1):
  b=B();b.on(T((PUMP.x,PUMP.y,0)));bottle(b,n,r,z,.392);k=max(.085,r*1.02)
  if n<4:b.lathe([(k*1.25,.012),(k*1.27,.020),(k*1.0,z-.012),(k*1.02,z-.002),(0,z-.002)],['coral','coral','cream','coral'],18);b.ring((0,0,.030),k*1.24,.010,'cream',18,5)
  else:b.lathe([(.150,.010),(.152,.030),(.136,.066),(0,.066)],['coral','cream','coral'],20)
  b.M=b.stack.pop();b.make('Bottle_%d'%n,root)
 b=B();b.box((.46,.70,.030),'wood',.008,T((0,.045,-.004)),1)
 for y in(-.19,.045,.28):b.box((.50,.05,.024),'steel',.006,T((0,y,-.018)),1)
 for s in(-1,1):
  for y in(-.19,.28):b.ball((s*.205,y,.010),(.015,.015,.010),'chrome',7,4)
 b.make('Coffin_Base',root)
 b=B();giant(b);p=PUMP+V((0,0,LIFT));b.lathe([(.105,LIFT+.010),(.105,LIFT+.030),(.075,LIFT+.075),(.046,LIFT+.19),(.040,p.z-.036)],['teal','white','white','white'],18,T((p.x,p.y,0)))
 # SPF, to infinity. For everybody driving behind
 b.box((.330,.026,.250),'gold',.010,T((0,-.345,LIFT-.060),(-9,0,0)),1);b.prism([(-.150,-.112),(.150,-.112),(.150,.112),(-.150,.112)],.008,'spf5','gold',.001,T((0,-.361,LIFT-.060),(-9,0,0))@frame(X,Z,-Y),art=('spf5',-.150,-.112,.150,.112));b.make('Bottle_5',root)
 empty('Lotion_Spot',root,PUMP+V((0,-.125,.028)));empty('Seat_5',root,(0,0,LIFT))
 # ---- clips
 BC=V((0,.02,.17));HC=V((0,.0,.47));CP=V((0,.055,.44));PT=CO@V((0,0,0))
 def pose_(pump=0,lean=0,bob=0,hd=(0,0,0),lid=0,brow=0,ear=0,jaw=0,cape=0,hr=None,hl=None,shade=(0,0,0),sq=1,side=0):
  # pump 0..1 is how far the plunger is down. hr, hl: hand positions, otherwise both rest on it
  D={'root':I4,'coffin':I4};dz=V((0,0,-.052*pump));D['pump']=Matrix.Translation(dz)
  D['body']=Matrix.Translation(BC+V((side,0,bob)))@(E3(lean,0,0).to_4x4()@Matrix.Diagonal((1/sq**.5,1/sq**.5,sq,1)))@Matrix.Translation(-BC)
  D['head']=D['body']@about(HC,E3(*hd));D['jaw']=D['head']@about((0,-.10,.53),E3(jaw,0,0));D['ears']=D['head']@about((0,.0,.62),E3(ear,0,0));D['lids']=D['head']@about((0,-.09,.64),E3(lid,0,0));D['brows']=D['head']@Matrix.Translation((0,0,brow));D['cape']=D['body']@about(CP,E3(cape,0,0));D['shade']=about((0,.30,.25),E3(*shade))
  for s,n,h in((-1,'R',hr),(1,'L',hl)):D['up.'+n],D['lo.'+n]=reach(SH[s],EL[s],HA[s],D['body']@SH[s],V(h) if h else HA[s]+dz,(s*1.0,.2,-.35))
  return D
 def idle(f):
  # one careful finger goes out into the sun. It smokes. Never again
  t=f-1;a=tau*t/96;go=ease([(0,0),(20,0),(34,1),(42,1),(46,1.1),(50,0),(96,0)],t);burn=ease([(0,0),(41,0),(45,1),(56,1),(70,0),(96,0)],t);w=burn*sin(t*2.4)
  h=HA[1].lerp(V((.34,-.27,.70)),go)+V((.02*w,0,.02*w*go));look=ease([(0,0),(18,0),(26,1),(44,1),(50,.2),(96,0)],t)
  return pose_(0,1.5*sin(a)-4*burn,.004*sin(2*a),(-6*look+5*burn+2*sin(2*a),7*look*0+4*w,24*look-14*burn*(t>48)),-14*burn,.010*look+.014*burn,-10*burn+4*sin(3*a),7*burn,5*sin(2*a)+6*burn,None,h,(1.5*sin(a),1.5*sin(a+1),0),1+.01*sin(2*a),0)
 def fire(f):
  # three desperate pushes per loop, and he looks up at the sun in between
  a=tau*(f-1)/8;p=max(0,sin(a))**.7 if sin(a)>0 else 0;q=cos(a);slow=tau*(f-1)/24
  return pose_(p,10+16*p,-.030*p,(-10*p-8+4*sin(slow),5*sin(slow),9*sin(slow)),-10,.006+.012*p,-14*p+6,4+7*p,16*p,None,None,(2*sin(slow),3*p,0),1-.06*p,0)
 absclip(rig,'Count_Pump',25,fire);absclip(rig,'Count_Idle',97,idle);shrink(root,GROW);return root
LIFT=.40
def giant(b):
 # the giant bottle lies on its side under the whole coffin and squirts to the rear like the small ones. Its middle is LIFT below the deck
 L_=.98;r=.205;z=.232;seg=28;y0=.52
 prof=[(r*.86,0),(r*.98,.030),(r,.09),(r,.72),(r*.93,.80),(r*.62,.88),(r*.36,.915)]
 b.on(T((0,y0,z))@T(r=(90,0,0)))
 b.loft([((0,0,q),X*p,Y*p) for p,q in prof[:3]],'white',seg);b.loft([((0,0,q),X*p,Y*p) for p,q in prof[3:]],'white',seg)
 b.M=b.stack.pop();v0,f0=len(b.v),len(b.f);n=seg;G=[[b.vt((r*1.006*sin(tau*j/n),y0-q,z+r*1.006*cos(tau*j/n))) for j in range(n+1)] for q in(.09,.72)]
 # the label twice, once for each side
 for j in range(n):
  u=j/n;s=0 if u<.5 else 1;k=(u-.07-.5*s)/.36;k2=k+1/n/.36;ok=k>-.02 and k2<1.03
  # left side reads towards the back of the car, right side towards the front
  vv=lambda t:1-min(1,max(0,t))
  uv=[(1,vv(k)),(1,vv(k2)),(0,vv(k2)),(0,vv(k))] if ok else None
  if ok and s==1:uv=[(0,1-vv(k)),(0,1-vv(k2)),(1,1-vv(k2)),(1,1-vv(k))]
  b.fc([G[0][j],G[0][j+1],G[1][j+1],G[1][j]],'spf5' if ok else 'lotion',uv)
 b.close(v0,f0)
 b.lathe([(.085,0),(.092,.010),(.092,.060),(.060,.075),(.052,.120),(0,.120)],['teal','teal','teal','teal','lotion'],18,T((0,y0-.905,z))@T(r=(90,0,0)))
 for y in(.36,-.10):
  b.tube([(-.24,y,.03),(-.225,y,.20),(-.205,y,.262)],[.022,.022,.016],'wood',7,sm=2,ends=True);b.tube([(.24,y,.03),(.225,y,.20),(.205,y,.262)],[.022,.022,.016],'wood',7,sm=2,ends=True);b.box((.52,.06,.045),'wooddk',.010,T((0,y,.018)),1)
 for y in(.30,-.05):b.box((.42,.05,.035),'wooddk',.008,T((0,y,z+r+.0)),1)
def slick():
 # one tile of the trail: 2 m long, 4 m wide for Radius 2. Front and back edge match, so the tiles make one long ribbon
 root=empty('Slick');b=B();ny,w=14,2.0;E_=lambda y,s:w*(1+.055*sin(pi*y*2+s)+.035*sin(pi*y*3+2*s+1));G=[]
 prof=((-1,0),(-.985,.030),(-.94,.046),(-.5,.038),(0,.034),(.5,.038),(.94,.046),(.985,.030),(1,0))
 for i in range(ny+1):
  y=-1+2*i/ny;G.append([b.vt((x*(E_(y,.4) if x<0 else E_(y,2.2)),y,z+(.006*sin(pi*y*2+x*5) if abs(x)<.95 else 0))) for x,z in prof])
 v0=0
 for i in range(ny):
  for j in range(len(prof)-1):b.fc([G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]],'lotion',[(.5,.42)]*4)
 b.close(0,0,Z)
 # the thick squirt on top, in big happy loops
 N=26;P=[(1.28*sin(pi*(-1+2*i/N))+.10*sin(3*pi*(-1+2*i/N)),-1+2*i/N,.052) for i in range(N+1)];tg=lambda y:V((1.28*pi*cos(pi*y)+.3*pi*cos(3*pi*y),1,0)).normalized();v0,f0=len(b.v),len(b.f);H=[]
 for x,y,z in P:n=Z.cross(tg(y));k=1+.10*sin(pi*y*6);H.append([b.vt(V((x,y,.030))+n*(.31*k*sin(a))+Z*(.155*k*max(0,cos(a))**.8)) for a in[radians(q) for q in(-90,-60,-30,0,30,60,90)]])
 for i in range(N):
  for j in range(6):b.fc([H[i][j],H[i+1][j],H[i+1][j+1],H[i][j+1]],'lotion',[((j)/6,.55+.4*i/N),((j)/6,.55+.4*(i+1)/N),((j+1)/6,.55+.4*(i+1)/N),((j+1)/6,.55+.4*i/N)])
 b.close(v0,f0,Z)
 for x,y,r in((-1.62,.45,.16),(1.55,-.35,.20),(-.35,-.72,.13),(.45,.62,.11),(-1.2,-.55,.09)):b.ball((x,y,.030),(r*1.4,r*1.3,r*.6),'lotion',11,4,z0=.45)
 m=b.make('Slick_Tile',root,sharp=70)
 # now and then somebody draws a sun. Put one on every fourth tile
 s=empty('Slick_Sun');b=B();c=V((0,0,.05));b.tube([(.42*cos(t),.42*sin(t),.05) for t in(tau*i/22 for i in range(22))],[(.11,.055)]*22,'lotion',7,up=Z,closed=True)
 for k in range(9):a=tau*k/9+.2;b.tube([(.66*cos(a),.66*sin(a),.045),(.98*cos(a+.05),.98*sin(a+.05),.045)],[(.085,.050),(.070,.040)],'lotion',7,up=Z,ends=True)
 for q in(-1,1):b.ball((q*.14,.09,.05),(.045,.065,.03),'ink',8,4)
 b.tube([(-.17,-.07,.05),(0,-.17,.05),(.17,-.07,.05)],[(.026,.02),(.034,.02),(.026,.02)],'ink',6,sm=3,up=Z,ends=True);sm_=b.make('Sun_Relief',s,sharp=70)
 def land(f):u=ease([(0,.02),(3,1.10),(6,.96),(9,1)],f-1);[setattr(o,'scale',(max(.05,u),1,max(.05,ease([(0,.1),(3,2.2),(6,.8),(9,1)],f-1)))) or setattr(o,'location',(0,0,0)) for o in(m,sm_)]
 def dry(f):u=smoothstep(0,24,f-1);[setattr(o,'scale',(1-.985*u,1,1-.9*u)) or setattr(o,'location',(0,0,-.03*u)) for o in(m,sm_)]
 clip([m,sm_],'Slick_Dry',25,dry,2);clip([m,sm_],'Slick_Land',10,land,1);return root
def glob():
 # what comes out of the spout. Points along -Y, 0.3 m thick. 2.2 times as big at level 5
 root=empty('Glob');b=B();b.lathe([(0,-.17),(.08,-.155),(.135,-.10),(.150,-.02),(.130,.07),(.085,.16),(.045,.25),(.016,.33),(0,.36)],'lotion',14,frame(X,-Z,Y))
 for x,y,z,r in((.10,.22,.05,.035),(-.09,.30,-.03,.028),(.02,.44,.02,.030),(-.04,.52,.03,.018)):b.ball((x,y,z),(r,r*1.4,r),'lotion',8,5)
 d=b.make('Glob_Drop',root,sharp=80);b=B();n=9
 for k in range(n):a=tau*k/n;l=(.62,.44,.53)[k%3];b.tube([(.12*cos(a),.12*sin(a),.04),(l*.6*cos(a),l*.6*sin(a),.10),(l*cos(a),l*sin(a),.16+.05*(k%2))],[.075,.050,.020],'lotion',7,sm=2,ends=True);b.ball((l*1.18*cos(a+.1),l*1.18*sin(a+.1),.26),(.035,)*3,'lotion',7,4)
 b.ball((0,0,.03),(.34,.34,.07),'lotion',16,5);s=b.make('Glob_Splat',root,sharp=80)
 def fly(f):a=tau*(f-1)/12;d.scale=(1+.07*sin(2*a),1-.10*sin(2*a),1+.07*sin(2*a+1));d.rotation_euler=(0,a,0);d.location=(0,0,0);s.scale=(.001,)*3;s.location=(0,0,0);s.rotation_euler=(0,0,0)
 def splat(f):t=f-1;d.scale=(.001,)*3;u=ease([(0,.3),(3,1.12),(6,1),(12,1.05)],t);h=ease([(0,.4),(2,1.6),(6,.9),(12,.05)],t);s.scale=(u,u,h);d.location=(0,0,0);d.rotation_euler=(0,0,0)
 for o in(d,s):o.rotation_mode='XYZ'
 clip([d,s],'Glob_Splat',13,splat,1);clip([d,s],'Glob_Fly',13,fly,1);linear('Glob_Fly');return root
FILE='sunscreen-slick';LOOPS=('Count_Pump','Count_Idle','Glob_Fly');LIMIT={'Count_Mesh':9000}
SPOTS={'Coffin':[((0,.30,2.18),180,'Roof, middle')]}
INSPECT={'Slick':(4,0,0),'Slick_Sun':(4,2.5,0),'Glob':(-1.5,0,.4)}
def icon_scene():
 # the count, his parasol and the big orange bottle. No deck, it gets small quickly
 show([bpy.data.objects['Coffin']]);level(4);play('Count_Pump');bpy.context.scene.frame_set(1);return [o for o in bpy.data.objects['Coffin'].children_recursive if o.type=='MESH' and not o.hide_render],-24,8
def build():
 collection('Sunscreen slick');return [count(),slick(),glob()]
def level(n):
 # what the game shows at each level
 O=bpy.data.objects
 for i in range(1,6):O['Bottle_%d'%i].hide_render=i!=n
 for k in('Count_Rig','Coffin_Base','Lotion_Spot'):
  o=O[k]
  if 'z0' not in o:o['z0']=o.location.z
  o.location.z=o['z0']+(LIFT*GROW if n==5 else 0)
