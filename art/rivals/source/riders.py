# Shared facial construction with the approved crowd. Different skull profiles, paint, hair, poses and kit.
def head():
 global bone
 bone='head'
 a,cy,z,h=[(.327,-.395,1.66,.61),(.347,-.078,1.46,.663),(.417,-.125,1.817,.774)][K]
 B=K==2
 face,skin,pink,metal,dark,white,eye,brow,cream='face skin pink gold ink white iris ink cream'.split()
 k=[.99,.91,.78][K]
 if B:
  prof=[(0,.49,.52,-.055),(.04,.73,.75,-.055),(.135,.94,.96,-.033),(.25,1,1,-.012),(.39,1,1,0),(.49,.96,.97,0),(.63,.95,.97,0),(.8,.965,.98,0),(.93,.8,.85,0),(1,.44,.6,0)]
 else:
  prof=[(0,.34,.51,-.034),(.055,.59,.76,-.03),(.155,.81,.915,-.017),(.276,.965,.99,-.006),(.4,1,1,0),(.52,.99,.99,0),(.68,.98,.98,0),(.8,.965,.977,0),(.94,.75,.8,0),(1,.38,.48,0)]
 body([(z+h*t,a*rx,a*.88*ry,cy+dy) for t,rx,ry,dy in prof],face,32 if B else 24,k,vs=[p[0] for p in prof])
 # relative face coordinates
 def p(x,y,v):return V((a*x,cy+a*y,z+h*v))
 def rad(x,y,v):return (a*x,a*y,a*v)
 for s in [-1,1]:
  ball(p(.98*s,-.015,.424),rad(.212,.145,.274),skin,12,7,(0,.23*s,0))
  ball(p(1.036*s,-.135,.426),rad(.116,.045,.153),pink,9,5,(0,.26*s,0))
  if s<0 or B:
   ball(p(s*1.047,-.14,.328),a*.062,metal,8,5)
  xx=.368 if B else .379; yy=-.776 if B else -.791;zz=.543 if B else .552
  c=p(s*xx,yy,zz+(.012 if s<0 and not B else 0));r=a*(.274 if B else .301);dep=a*.139;rz=a*(.252 if B else (.316 if K==0 else .334))
  R=Matrix.Rotation((.20 if B else .31)*s,3,'Z')
  ts=[-.34+3.822*i/12 for i in range(13)]
  tube([c+R@V((r*.935*cos(t),-dep*.357,rz*.938*sin(t))) for t in ts],[a*(.002+.043*sin(pi*i/12)**.62) for i in range(13)],dark,6)
  ball(c,(r,dep,rz),white,16,9,R)
  ir=a*(.154 if B else .181)
  def pt(x,v):
   return c+R@V((x-s*.049*a,-dep*sqrt(max(0,1-((x-s*.049*a)/r)**2-((v+.006)/rz)**2))-.003,v+.006))
  rings=[]
  for t in [0,.62,1,1.076]:
   nodes=[]
   for i in range(16):
    u=cos(tau*i/16)*t;v=sin(tau*i/16)*t;nodes.append((vtx(pt(ir*u,ir*1.08*v)),(.5+.49*u,.5+.49*v)))
   rings.append(nodes)
  for j in range(3):
   for i in range(16):
    l=(i+1)%16;q=[rings[j][i],rings[j+1][i],rings[j+1][l],rings[j][l]]
    if not j:q.pop()
    f([v[0] for v in q],eye if j<2 else dark,[v[1] for v in q])
  if B:
   path=[(.025,-.94,.588),(.129,-.968,.599),(.368,-.963,.651),(.565,-.892,.701),(.76,-.747,.713),(.872,-.605,.677)]
  elif K==0:path=[(.04,-.96,.656),(.23,-.957,.683),(.47,-.87,.747),(.62,-.787,.75),(.782,-.642,.702)]
  elif s<0:path=[(.074,-.951,.717),(.199,-.976,.79),(.437,-.916,.819),(.588,-.807,.812),(.788,-.633,.735)]
  else:path=[(.073,-.95,.664),(.224,-.965,.709),(.41,-.931,.729),(.596,-.793,.726),(.767,-.632,.692)]
  tube([p(x*s,y,v) for x,y,v in path],[a*r for r in ([.049,.114,.127,.102,.072,.012] if B else [.028,.072,.07,.046,.008])],'hair' if B else brow,9,axis=Z)
 # nose & zinc
 ball(p(0,-.906,.426),rad(.256 if B else .191,.198,.152),pink,16,9)
 for s in [-1,1]:
  ball(p(s*.128,-1.039,.387),rad(.055,.022,.031),brow,8,4,(0,.15*s,0))
 tube([p(x,-1.071+.065*(abs(x)/.18)**2,.463+.01*cos(x*18)) for x in [-.175,-.132,-.075,0,.075,.137,.18]],[a*r for r in [.006,.041,.045,.049,.045,.035,.006]],'pop' if K==1 else cream,7)
 ball(p(0,.175,.69),rad(1.064,.89,.794),'root',18,10)
 def lock(q,w,m='hair',n=9):
  arc([p(*pt) for pt in q],[a*r for r in w],m,n)
 def stripe(t,x,y,ht,m):
  ovalband(z+h*t,a*x,a*y,a*ht,m,cy+.055,24,.91)
 if K==0:
  for s in [-1,1]:
   # lashes and brass hoops
   for i in range(2):
    tube([p(s*.58,-.853,.635-i*.031),p(s*.682,-.82,.646-i*.032),p(s*(.75+.036*i),-.774,.694-i*.061)],[a*.042,a*.035,.001],'ink',6)
   ring(p(s*1.064,-.136,.263),X*.034,Z*.054,.009,'gold',13,5)
   lock([(.688*s,-.31,.924),(.921*s,-.385,.742),(.927*s,-.363,.484),(1.012*s,-.318,.284),(1.116*s,-.358,.22)],[.231,.178,.119,.078,.008])
   lock([(.81*s,.06,.76),(.972*s,.241,.51),(.931*s,.36,.259),(.747*s,.574,.115)],[.21,.19,.169,.016])
  for j in range(-2,3):
   x=j*.32
   lock([(x,.34,.97),(x,.835-.26*x*x,.661),(x*.84,.93-.27*x*x,.38),(x*.63,.796,.267)],[.224,.26,.222,.068])
  stripe(.81,1.086,1.169,.231,'trim');stripe(.849,1.09,1.174,.04,'cream')
  # high swept forelock and a knotted ponytail
  for j in range(3):
   b=.275*j
   lock([(.795,-.46+b,.807),(.548,-.679+b,1.011),(-.193,-.698+b,1.037+.055*j),(-.76,-.515+b,.994),(-1.046,-.242+b,.935)],[.156,.317,.347,.225,.022])
  lock([(.412,-.821,.974),(-.21,-.985,.928),(-.692,-.823,.958),(-.964,-.563,1.05)],[.18,.207,.111,.012])
  lock([(.448,-.989,1.026),(-.2,-1.18,.959),(-.637,-.942,.951)],[.006,.039,.003],'glint',5)
  ball(p(0,.67,1.049),rad(.435,.448,.417),'trim',12,7)
  for j in range(-2,3):
   x=j*.216;u=.12*j*j
   lock([(x*.4,.69,1.048),(x,.985,1.237-u*.14),(x*1.04,1.44,1.17-u*.28),(x*.94,1.994,.933-u*.382),(x*.85+.203,2.491,.895-u*.412),(x*.66+.49,2.844-u,.989-u*.38)],[.137,.282,.319,.251,.154,.006],'hair',8)
  if variant==1:
   for s in [-1,1]:ball(p(s*1.016,.003,.466),rad(.24,.3,.33),'navy',12,7);band(p(s*1.21,.015,.46),X,.074,.031,'paint',12)
   ring(p(0,.07,.62),X*.355,Z*.359,.021,'navy',22)
  elif variant==2:
   for s in [-1,1]:
    ball(p(s*.411,-.887,.985),rad(.438,.16,.312),'pop',12,7,(0,.21*s,0),.68);ball(p(s*.411,-.929,.985),rad(.373,.16,.245),'indigo',12,7,(0,.21*s,0),.68)
   rod(p(-.12,-1,.99),p(.12,-1,.99),.022,'pop')
  else:flower(p(.951,-.657,.811),.148,'cream',.5)
 elif K==1:
  # sun-bleached short locs, snapback worn backwards
  for j in range(16):
   t=(j+2)*tau/19
   x,y=sin(t),-cos(t)
   if y<-.6:continue
   u=sin(j*2.6)*.068
   lock([(x*.7,y*.62,.887),(x*.95,y*.91,.71),(x*1.12,y*1.08,.49+u),(x*1.26,y*1.2,.324+u),(x*1.25,y*1.2,.254+u)],[.26,.292,.238,.193,.092])
   if j%3==0:band(p(x*1.204,y*1.168,.386+u),Z,.079,.045,'gold',9)
  for i in range(-2,3):
   x=i*.33;ball(p(x,-.594+.28*x*x,.869),rad(.302,.323,.291),'hair',10,7)
  if variant:
   stripe(.817,1.247,1.293,.252,'trim');stripe(.821,1.254,1.30,.052,'pop')
   for j in range(12):
    t=j*tau/12;ball(p(.897*sin(t),.84*cos(t),1.014),rad(.369,.373,.401),'hair',10,6)
   ball(p(0,.06,1.146),rad(.922,.891,.521),'hair',12,7)
   for s in [-1,1]:ball(p(s*1.1,.01,.51),rad(.217,.291,.331),'pop',10,6)
  else:
   ball(p(0,.13,.939),rad(1.2,1.195,.717),'trim',20,10,k=.79)
   stripe(.806,1.244,1.271,.26,'paint')
   ball(p(0,1.014,.808),rad(1.01,1.089,.108),'paint',18,7,(-.12,0,0),.7)
   ball(p(0,.13,1.318),rad(.146,.146,.086),'pop')
   block(p(0,-1.159,.816),rad(.464,.067,.103),'navy',.52)
   for j in range(-2,3):ball(p(j*.15,-1.224,.814),.013,'pop',6,4)
  for s in [-1,1]:
   lock([(.3*s,-.799,.202),(.555*s,-.682,.281),(.653*s,-.61,.317)],[.01,.052,.002],'cream',6)
  lock([(-.291,-.845,.063),(0,-.916,.013),(.174,-.869,.041)],[.017,.139,.029],'root')
 else:
  for j in range(11):
   t=(j+2.5)*tau/15;x,y=sin(t),-cos(t)
   lock([(x*.77,y*.754,.816),(x*.973,y*.977,.593),(x,y*1.008,.327),(x*1.176,y*1.23,.141),(x*1.28,y*1.37,.182)],[.19,.231,.258,.165,.006],'hair',7)
  for s in [-1,1]:
   lock([(.754*s,-.597,.72),(.906*s,-.462,.553),(.895*s,-.483,.352),(.779*s,-.61,.289)],[.101,.177,.121,.008])
   lock([(.059*s,-.969,.361),(.249*s,-1.057,.333),(.562*s,-1,.295),(.912*s,-.825,.344),(1.141*s,-.757,.471)],[.111,.197,.177,.113,.004])
   lock([(.109*s,-1.129,.374),(.269*s,-1.213,.354),(.619*s,-1.141,.319),(.834*s,-1,.352)],[.006,.037,.029,.002],'glint',5)
   lock([(.084*s,-.934,.608),(.376*s,-.968,.686),(.697*s,-.818,.752),(.92*s,-.604,.752)],[.056,.132,.102,.008])
  for j in range(-3,4):
   x=j*.139;lock([(x,-.804,.102),(x,-.908,.026+x*x*.21),(x*.84,-.829,-.105+x*x*.6)],[.069,.131,.005],'hair',7)
  if variant:
   stripe(.788,1.103,1.16,.28,'pop');stripe(.765,1.106,1.165,.057,'trim')
   for i in range(-3,4):
    x=i*.253;lock([(x,-.567,.852),(x,-.425,1.092),(x,.203,1.24-.22*x*x),(x,.843,1.197-.291*x*x),(x,1.261,1.303-.36*x*x)],[.167,.286,.293,.168,.003])
  else:
   ball(p(0,.137,.941),rad(1.018,1.021,.677),'navy',20,11,k=.8)
   stripe(.859,1.136,1.204,.324,'trim');stripe(.804,1.141,1.209,.052,'pop')
   for j in range(17):
    t=j*tau/17;lock([(1.02*sin(t),.122-1.01*cos(t),.934),(.91*sin(t),.122-.91*cos(t),1.147),(.281*sin(t),.121-.281*cos(t),1.281)],[.194,.183,.132],'trim',6)
   ball(p(0,.12,1.326),rad(.201,.201,.109),'trim',12,7)
   block(p(0,-1.079,.864),rad(.241,.051,.122),'pop',.37);coin(p(0,-1.134,.864),X*.086,Z*.085,'plate')
def torso():
 global bone,hip,shoulder,handpts
 bn('root',(0,0,0),(0,0,.25))
 hip,shoulder,chin=[((0,.082,1.176),(0,-.218,1.654),(0,-.365,1.766)),((0,.144,.893),(0,.01,1.431),(0,-.075,1.565)),((0,.176,1.181),(0,-.039,1.781),(0,-.102,1.948))][K]
 hip,shoulder,chin=map(V,(hip,shoulder,chin))
 p=bn('pelvis',hip,hip.lerp(shoulder,.25),'root');sp=bn('spine',bones[p][1],hip.lerp(shoulder,.65),p);ch=bn('chest',bones[sp][1],shoulder,sp)
 ne=bn('neck',shoulder,chin,ch);bn('head',chin,chin+Z*.42,ne)
 bone=p;u=[.211,.247,.396][K];v=[.172,.198,.296][K]
 body([(hip.z+z*u,u*x,v*y,hip.y) for z,x,y in [(-.62,.51,.56),(-.49,.842,.86),(-.162,1,1),(.293,.984,.956),(.66,.822,.816)]],'short',16,.8)
 bone=ch
 tube([shoulder-Z*.098,shoulder,chin,chin+Z*.078],[u*.713,u*.714,u*.62,u*.68],'skin',12,w=[ch,ch,ne,ne])
 shape=[[(.137,.902,.847),(.2,.853,.803),(.299,.807,.812),(.46,.738,.77),(.607,.815,.855),(.744,1.061,1.208),(.849,1.128,1.242),(.99,1.066,.85),(1.101,.612,.53)],[(.13,.941,.93),(.193,.969,.955),(.242,.895,.872),(.42,.827,.862),(.62,.919,1),(.792,1.19,1.071),(.91,1.238,1.045),(1.01,1.101,.93),(1.131,.628,.6)],[(.087,.906,.975),(.148,1.025,1.052),(.263,1.065,1.14),(.434,1.163,1.278),(.588,1.213,1.302),(.763,1.302,1.267),(.949,1.381,1.147),(1.038,1.259,1.073),(1.17,.756,.692)]][K]
 body([(hip.z+(shoulder.z-hip.z)*t,u*a,v*b,hip.lerp(shoulder,t).y) for t,a,b in shape],'shirt',24,.9,[p,mix(p,sp,.36),sp,sp,mix(sp,ch,.51),ch,ch,ch,ch])
 bone=p;ovalband(hip.z+.166*u,u*1.048,v*1.048,.058,'navy',hip.y,16,.84);ovalband(hip.z+.208*u,u*1.056,v*1.056,.015,'pop',hip.y,16,.84)
 bone=ch
 if K==1:
  path=[shoulder+V((.212*sin(t),-.191*cos(t)-.034,.084-.244*max(cos(t),0))) for t in [j*tau/20 for j in range(21)]]
  tube(path,.012,'gold',5)
  for j in range(-4,5):ball(path[j if j>=0 else 20+j],.024,'cream' if j%3 else 'gold',7,4)
  tube([path[0],path[0]+V((0,-.02,-.058)),path[0]+V((.027,-.008,-.103))],[.019,.039,.003],'cream',8)
 handpts={}
def legs(s):
 global bone
 t='.L' if s>0 else '.R'
 a=hip+X*s*[.098,.124,.192][K]
 b,c,yaw=[((s*.268,-.5 if s>0 else .134,.959),(s*.078,-.36 if s>0 else .517,.671),.798 if s>0 else 1.217),((s*.248,-.207,1.10),(s*.276,-.459,.791),s*.25),((s*.362,-.345,1.203),(s*.364,-.561,.866),s*.19)][K]
 b,c=V(b),V(c);w=[1,1.086,1.47][K]
 thigh=bn('thigh'+t,a,b,'pelvis');calf=bn('calf'+t,b,c,thigh);foot=bn('foot'+t,c,c+R(yaw)@V((0,-.226,-.05)),calf)
 bone=thigh
 tube([a,a.lerp(b,.37),a.lerp(b,.8),b,b.lerp(c,.22),b.lerp(c,.51),b.lerp(c,.887),c],[w*r for r in [.119,.118,.086,.091,.094,.085,.059,.061]],'skin',12,w=[thigh]*3+[mix(thigh,calf,.5)]+[calf]*4)
 h=.46 if K==0 else .789
 span(a,b,[(-.186,.099*w),(0,.13*w),(.27,.139*w),(h-.048,.135*w),(h,.129*w)],'short',14,w=[mix('pelvis',thigh,.44),mix('pelvis',thigh,.66),thigh,thigh,thigh],vs=[1,.85,.44,.027,0])
 bone=calf;ball(b,.087*w,'skin',10,6);trim(c.lerp(b,.211),b,.076*w,.056*w,'navy',10);trim(c.lerp(b,.245),b,.078*w,.015*w,'pop',10)
 bone=foot;z0=c.z-.132*w;M=R(yaw)
 def point(x,y,z):return V((c.x,c.y,z0))+M@V((s*x,y,z))*w
 loft([(point(0,-.079,z),M@X*(x*w),M@Y*(y*w)) for z,x,y in [(0,.108,.21),(.014,.126,.221),(.044,.125,.22),(.061,.119,.21)]],['navy','navy','pop'],12,power=.68)
 ball(point(0,-.062,.113),V((.11,.177,.079))*w,'skin',12,7,M,.79)
 for i in range(4):ball(point(-.069+i*.053,-.238+i*.012,.091),V((.038-i*.003,.063-i*.007,.041-i*.003))*w,'skin',8,5,M)
 for j in range(3):
  y=-.127-.026*j
  tube([point(x,y,z) for x,z in [(-.113,.052),(-.108,.127),(-.072,.176),(0,.186),(.071,.176),(.11,.132),(.116,.049)]],.019*w,'cream' if j==1 else 'trim',6)
def arms(s):
 global bone
 t='.L' if s>0 else '.R'
 a=shoulder+X*s*[.207,.263,.493][K]-Z*.038
 b,c=[(((.484,-.094,1.386),(.622,-.527,1.314)) if s>0 else ((-.463,.049,1.57),(-.66,.361,1.691))),((s*.501,-.131,1.145),(s*.384,-.47,1.256)),((s*.784,-.191,1.474),(s*.591,-.6,1.544))][K]
 w=[1,1.2,1.87][K];b,c=V(b),V(c)
 clav=bn('clavicle'+t,shoulder,a,'chest');upper=bn('upperarm'+t,a,b,clav);lower=bn('forearm'+t,b,c,upper)
 palm=c+(c-b).normalized()*.087*w
 hand=bn('hand'+t,c,palm+(palm-c)*.6,lower);handpts[s]=palm
 bone=upper
 tube([a.lerp(b,-.256),a.lerp(b,-.131),a,a.lerp(b,.25),a.lerp(b,.64),b,b.lerp(c,.26),b.lerp(c,.56),b.lerp(c,.87),c],[w*r for r in [.037,.081,.108,.108,.086,.071,.097,.087,.062,.063]],'skin',12,w=[mix(clav,upper,.29),mix(clav,upper,.56),upper,upper,upper,mix(upper,lower,.55),lower,lower,lower,lower])
 ball(b,.074*w,'skin',10,6)
 if K==0:
  span(a,b,[(-.28,.045),(-.159,.102),(.012,.118),(.37,.112),(.526,.102),(.569,.099)],['paint','paint','paint','trim','pop'],12)
 elif K==2 or variant:
  for j,h,m in [(.445,.068,'navy'),(.556,.022,'trim')]:trim(a.lerp(b,j),b,.11*w,h*w,m,12)
 bone=lower;trim(b.lerp(c,.787),c,.081*w,.092*w,'trim',12);trim(b.lerp(c,.748),c,.085*w,.022*w,'pop',12)
 bone=hand
 if K:
  ball(palm,(.107*w,.118*w,.108*w),'skin',12,8,k=.747)
  for j in range(4):
   p=palm+V((s*(j-1.5)*.052,-.08+.007*abs(j-1),-.009-.007*j))*w
   ball(p,(.036*w,.055*w,(.077-.006*j)*w),'skin',9,6,k=.75)
   ball(p+V((0,.037,-.045))*w,(.034*w,.052*w,.039*w),'skin',8,5)
  tube([palm+V((s*x,y,z))*w for x,y,z in [(-.057,.018,.022),(-.097,-.035,.021),(-.117,-.068,.028),(-.081,-.107,.039),(-.045,-.112,.043)]],[r*w for r in [.056,.049,.044,.04,.009]],'skin',9)
 else:
  def pt(x,y,z):return palm+V((x*s,-s*y,z))
  ball(palm,(.095,.117,.062),'skin',12,7,(0,.08,-.43),.8)
  for i in range(4):
   x=(i-1.5)*.046
   tube([pt(x,.047,0),pt(x+.027,.112,.006),pt(x*1.32+.043,.173-.009*abs(i-1),-.006),pt(x*1.56+.06,.212-.014*abs(i-1),-.031),pt(x*1.61+.062,.22-.014*abs(i-1),-.042)],[.029,.027,.024,.021,.006],'skin',8)
  tube([pt(-.061,-.038,0),pt(-.101,.024,-.009),pt(-.128,.081,-.018),pt(-.124,.127,-.03),pt(-.118,.135,-.036)],[.043,.038,.03,.023,.006],'skin',8)
