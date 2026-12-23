# wheels spin on local X; the propeller spins on local Y
def wheels():
 global dims
 dims=[(.202,.468,.819,.119),(.32,.916,.747,.162),(.49,1.155,.928,.24)][K]
 r,x,y,h=dims
 for ax in [-1,1]:
  rod((-x,y*ax,r),(x,y*ax,r),r*.23,'gun',10)
  for s in [-1,1]:
   a=V((x*s,ax*y,r));d=s*X
   rod(a-d*h,a-d*h*2.08,r*.336,'steel',9)
   rod(a-d*h*1.45,(x*.45*s,y*ax*.74,[.44,.604,.81][K]),r*.157,'trim',8)
 mesh('Trucks',parent=ride)
 for ax in [-1,1]:
  for s in [-1,1]:
   a=V((x*s,ax*y,r));d=s*X
   def at(u):return a+d*h*u
   tread=[(-1.005,.596),(-1,.771),(-.89,.907),(-.751,.967),(.704,.967),(.851,.916),(1,.786),(1.005,.601),(.885,.521)]
   loft([(at(u),Z*v*r,-Y*s*v*r) for u,v in tread],'black' if K else 'navy',20)
   if K:
    # alternating paddle lugs
    for j in range(16):
     t=tau*j/16
     for k in [-1,1]:
      q=t+.042*k;u=Y*cos(q)+Z*sin(q);v=-Y*sin(q)+Z*cos(q)
      pts=[a+X*h*k*f+u*r*.948+v*r*f*.137 for f in [-.06,.807]]
      tube(pts,[(.11*r,.052*r)]*2,'tread',6,axis=v,k=.454)
   else:
    for k in [-1,1]:ring(at(k*.31),Y*r*.942,Z*r*.942,.013,'tread',20,5)
   for u,l,rad,m in [(.929,.151,.644,'steel'),(1.005,.114,.564,'pop' if K==0 else 'paint'),(1.074,.051,.446,'navy'),(1.125,.18,.226,'gold'),(1.257,.154,.15,'trim')]:
    band(at(u),d,r*rad,h*l,m,14)
   if K:
    ring(at(1.005),Y*r*.74,Z*r*.74,.006,'rope' if K==2 else 'cream',20,4)
   for j in range(5):
    t=tau*j/5;u=Y*cos(t)+Z*sin(t)
    rod(at(1.132)+u*r*.17,at(1.084)+u*r*.459,r*.063,'steel',6)
    if K:rod(at(1.04)+u*r*.501,at(1.116)+u*r*.501,r*.041,'gold',6)
   mesh('Wheel_'+('Front' if ax<0 else 'Rear')+('_L' if s>0 else '_R'),a,ride)
def jets():
 # Laminated surfboard, rolled rails, slotted fins, scuba bottles strapped on as boosters
 rows=[]
 def deck(y):return .471+.181*max(-y/1.421,0)**4+.091*max(y/1.331,0)**4
 for y,w in [(1.351,.268),(1.316,.381),(1.115,.455),(.76,.506),(.421,.528),(.03,.533),(-.391,.499),(-.69,.436),(-.94,.357),(-1.164,.267),(-1.341,.144),(-1.421,.046),(-1.436,.009)]:rows.append((V((0,y,deck(y))),X*w,Z*(.065-.023*(abs(y)/1.46)**4)))
 loft(rows,'wrap',16,power=.615,uvfun=lambda v:((1.45-v.y)/2.921,.5+v.x/1.08))
 for s in [-1,1]:
  tube([c+u*s for c,u,v in rows],.018,'cream',7)
  tube([c+u*s-Z*.021 for c,u,v in rows],.012,'trim',6)
  # tank straps and valves
  a=V((.494*s,.208,.734));b=V((.534*s,1.326,.808));d=(b-a).normalized()
  span(a,b,[(0,.047),(.061,.13),(.14,.179),(.231,.183),(.814,.183),(.86,.179),(.922,.151),(.98,.156),(1,.167)],['steel','pop','paint','paint','paint','steel','gun','steel'],14)
  for j,r,h,m in [(.229,.193,.085,'navy'),(.294,.189,.031,'cream'),(.728,.193,.082,'navy'),(.789,.189,.031,'cream'),(.973,.195,.15,'navy'),(1.034,.21,.071,'gold'),(1.081,.186,.062,'steel'),(1.113,.152,.025,'ink'),(1.124,.113,.019,'ice'),(1.131,.08,.02,'sea')]:
   band(a.lerp(b,j),d,r,h,m,14)
  for j in [.229,.728]:block(a.lerp(b,j)-Z*.155-X*s*.086,(.106,.056,.122),'gun',.32,8,4)
  rod(a-Y*.115,a,.046,'gold');band(a-Y*.126,Y,.081,.059,'trim',10)
  arc([a-Y*.092,a-Y*.22-Z*.059,a-Y*.197-Z*.213,a-Y*.123-Z*.288-X*s*.092],[.029]*4,'navy')
  band(a+Y*.454+X*s*.18,X,.125,.032,'navy')
  coin(a+Y*.454+X*s*.198,Y*s*.116,Z*.116,'plate',16)
  for j in range(1+int(variant==1)):
   y=1.014-.344*j
   tube([(.53*s,y,.933),(.588*s,y+.094,1.057),(.68*s,y+.281,1.211-j*.121),(.736*s,y+.39,1.256-j*.133)],[(.201,.031),(.155,.028),(.072,.022),(.008,.008)],['trim','trim','pop'],8,axis=Y)
  # lamps
  band((s*.334,-.683,.51),Y,.079,.186,'navy',10);band((s*.334,-.789,.51),Y,.066,.046,'gold',10);ball((s*.334,-.824,.51),(.051,.019,.051),'white',9,5)
 for y in [-.375,.542]:
  block((0,y,.532),(.291,.243,.012),'navy',.48,12,4)
  for j in [-1,0,1]:block((0,y+.113*j,.543),(.238,.012,.007),'tread',.45,8,4)
 # Form the nose roundel along the laminated shell
 ctr=V((0,-1.041,.606));az=V((0,.171,-.04))
 ball(ctr-Z*.009,(.182,.181,.013),'navy',18,6,(-.227,0,0),.62)
 coin(ctr+Z*.008,X*.174,az,'plate')
 for s in [-1,1]:
  # hand-cut side vents on each bottle
  for j in range(3):
   block((s*.553,.676+.079*j,.937+j*.006),(.076,.022,.012),'navy',.52,8,4,(.06,0,-s*.235))
  for j in range(6):
   t=tau*j/6
   ball((s*.536+.189*cos(t),1.386,.81+.19*sin(t)),.013,'steel',6,4)
  rod((s*.284,-.82,.209),(s*.179,-.715,.451),.033,'gold')
  block((s*.255,-.795,.249),(.045,.062,.039),'trim',.5,8,4)
  rod((s*.283,.819,.209),(s*.261,.811,.468),.043,'gold')
 # skid pan
 block((0,0,.393),(.219,.906,.057),'navy')

 block((0,1.345,.592),(.243,.039,.052),'navy')
 block((0,1.38,.592),(.213,.022,.029),'lamp')
 mesh('Jetboard',parent=ride)
def grips():
 # Tiller
 z,y=handpts[1].z,handpts[1].y;x=handpts[1].x
 rod((0,y,z),(0,y+.118,.583),.049 if K==1 else .072,'steel',12)
 band((0,y,z),X,.093 if K==1 else .131,.308,'trim')
 for s,p in handpts.items():
  rod((0,y,z),p+X*s*.158,.044 if K==1 else .066,'gun')
  band(p,X,.056 if K==1 else .08,.312 if K==1 else .513,'navy')
  band(p+X*s*(.168 if K==1 else .26),X,.069 if K==1 else .094,.065,'pop')
  band(p-X*s*(.161 if K==1 else .251),X,.065 if K==1 else .094,.055,'gold')
 mesh('Tiller',(0,y,z),ride)
def flamingo():
 block((0,.074,.497),(.674,.973,.209),'trim');block((0,.059,.64),(.703,.988,.096),'cream')
 for s in [-1,1]:
  block((s*.315,-.916,.515),(.122,.044,.111),'navy');band((s*.315,-.966,.515),Y,.097,.042,'gold');ball((s*.315,-1,.515),(.081,.036,.081),'white',9,6)
  arc([(s*.551,-.941,.491),(s*.64,-1.112,.373),(s*.504,-1.207,.348),(0,-1.222,.339)],[.049]*4,'gun')
 # vinyl pool ring and piping 
 def loop(x,y,z,r,m,n=32,l=12):
  rows=[]
  for j in range(n+1):
   t=j*tau/n;u=V((sin(t),-cos(t),0))
   rows.append(((x*sin(t),y*(-cos(t))+.084,z),Z*r,u*r))
  start=len(faces)
  loft(rows,m,l,False)
  if m=='wrap':
   for ix in range(start,len(faces)):
    i,j=divmod(ix-start,l)
    # along and around, repeat twice with a vinyl seam
    u,v=(i%(n//2))/(n//2),j/l
    uvs[ix]=[(u,v),(u,v+1/l),(u+2/n,v+1/l),(u+2/n,v)]
 loop(.748,.894,.851,.251,'wrap')
 loop(.999,1.145,.849,.014,'cream',32,5)
 # Raised tail feathers and wings
 for s in [-1,1]:
  for j in range(3):
   ball((s*(.929+.047*j),.208-.099*j,1.027-.084*j),(.142,.556-.063*j,.127),'paint' if j!=1 else 'cream',12,7,(.351+.087*j,.05*s,0))
  band((s*1.09,-.057,.958),X,.165,.044,'trim',14)
  coin((s*1.115,-.057,.958),Y*s*.148,Z*.148,'plate',18)
  tube([(s*.238,.914,.91),(s*.343,1.083,1.081),(s*.439,1.269,1.246),(s*.478,1.309,1.38)],[.189,.191,.115,.011],'paint',10)
  band((s*.604,.969,.766),Y,.109,.087,'navy',10);ball((s*.604,1.026,.766),(.081,.043,.081),'lamp',9,5)
 # S neck, two part curved bill and curious eyes
 q=[(0,-.852,.817),(0,-1.066,.96),(-.055,-1.19,1.152),(-.138,-1.174,1.378),(-.182,-1.193,1.507),(-.189,-1.365,1.596)]
 arc(q,[.247,.201,.147,.129,.151,.181],'paint',13)
 ball((-.184,-1.384,1.567),(.223,.254,.232),'paint',16,10)
 tube([(-.18,-1.51,1.544),(-.169,-1.621,1.538),(-.152,-1.729,1.501),(-.142,-1.79,1.418),(-.136,-1.811,1.351),(-.133,-1.783,1.285)],[(.141,.12),(.147,.115),(.112,.11),(.097,.099),(.061,.055),(.014,.01)],['cream','yellow','navy','navy','navy'],12)
 for s in [-1,1]:
  e=V((-.179+.153*s,-1.524,1.623));ball(e,.066,'cream',10,6);ball(e+V((.038*s,-.038,.002)),.038,'ink',9,5);ball(e+V((.049*s,-.069,.017)),.012,'white',6,4)
 if variant:
  flower((-.362,-1.458,1.712),.114,'cream')
 else:
  for j in range(3):
   tube([(-.186,-1.31,1.739),(-.148+.062*j,-1.254,1.831),(-.159+.096*j,-1.173,1.882-.023*j)],[.05,.046,.002],'paint',7)
 # outboard
 block((0,1.146,.878),(.32,.265,.297),'trim');block((0,1.151,1.127),(.347,.291,.109),'cream')
 band((0,1.42,.79),Y,.346,.162,'gun',18);band((0,1.499,.79),Y,.311,.049,'navy',18)
 ring((0,1.561,.79),X*.32,Z*.32,.033,'pop',24,7)
 for s in [-1,1]:
  # molded cooler catches
  block((s*.518,-.91,.523),(.046,.026,.097),'gold',.51,8,4)
  for j in range(3):
   band((s*(.088+.041*j),1.446,1.138),Y,.014,.027,'navy',6)
  rod((s*.394,1.067,.597),(s*.301,1.415,.796),.033,'steel')
 # stern pull cord
 block((0,1.47,1.137),(.072,.043,.031),'paint',.38,8,4)
 mesh('PoolSled',parent=ride)
 pt=V((0,1.572,.79))
 for j in range(4):
  t=tau*j/4;u=X*cos(t)+Z*sin(t);v=-X*sin(t)+Z*cos(t)
  tube([pt,pt+u*.138,pt+u*.221+v*.053,pt+u*.265+v*.094],[(.029,.017),(.064,.024),(.069,.024),(.024,.014)],'steel',8,axis=v)
 band(pt,Y,.097,.154,'gold');ball(pt+Y*.079,.062,'paint')
 mesh('Propeller',pt,ride)
def vehicle():
 wheels()
 if not K:jets()
 else:
  grips()
  if K==1:flamingo()
  else:rescue()
def rescue():
 # Blunt lifeboat prow, raked rubrails and a notched well for the driver
 outline=[(0,-1.672),(.315,-1.63),(.591,-1.52),(.799,-1.367),(.876,-1.101),(.896,-.487),(.981,.18),(.942,.989),(.816,1.368),(.656,1.45),(0,1.45)]
 length=len(outline)-1
 def hull(t,z=0):
  return [V((s*x*t,y*t,z+(.131*max(-y/1.68,0)**3 if z>1 else 0))) for s,seq in [(1,outline),(-1,outline[-2::-1])] for x,y in seq]
 rows=[(.641,.35),(.749,.426),(.84,.564),(.98,1.076),(1,1.178),(1,1.215),(.957,1.25),(.877,1.234),(.812,1.16),(.71,.646)]
 rings=[[vtx(p) for p in hull(a,z)[:-1]] for a,z in rows]
 f(rings[0],'navy',flip=True);f(rings[-1],'wood')
 for j in range(len(rows)-1):
  for i in range(2*length):
   l=(i+1)%(2*length);q=i if i<length else i-2*length
   m=['navy','cream','paint','paint','trim','wood','wood','trim','navy'][j]
   if -4<=q<4 and j in (2,3):
    m='wrap'
    v,w=([0,.822] if j==2 else [.822,1])
    u=.5+q/8
    uv=[(u,v),(u+.125,v),(u+.125,w),(u,w)]
   else:uv=[(0,0),(1,0),(1,1),(0,1)]
   f([rings[j][i],rings[j][l],rings[j+1][l],rings[j+1][i]],m,uv)
 for a,z,w,m in [(.99,1.115,.058,'navy'),(1.008,1.186,.041,'pop'),(.861,.604,.031,'cream')]:
  tube(hull(a,z),w,m,8,axis=Z)
 block((0,.632,1.181),(.603,.166,.329),'trim');block((0,.083,.964),(.581,.513,.121),'navy')
 # driftwood battering ram
 arc([(-1.138,-1.586,.487),(-.91,-1.685,.49),(0,-1.788,.496),(.91,-1.685,.49),(1.138,-1.586,.487)],[.104]*5,'gun',10)
 for s in [-1,1]:
  a=V((.758*s,-1.7,.503))
  for i in [-1,0,1]:band(a+X*s*.065*i,(s,.24,0),.126,.052,'pop' if i else 'navy',10)
  rod(a,(s*.731,-1.062,.664),.067,'gun')
  for j in [-1,1]:
   p=V((s*1.058,j*.936,1.098))
   block(p,(.306,.416,.091),'trim',.49,12,6)
   band(p-Y*.387,Y,.132 if j<0 else .093,.087,'gold' if j==-1 else 'gun',10)
   ball(p-Y*.432,(.114,.024,.114),'navy' if j<0 else 'lamp',10,5)
   if j>0:
    band(p+Y*.397,Y,.122,.099,'gun');ball(p+Y*.449,(.1,.041,.1),'lamp')
  # fenders on either side
  a=V((s*1.007,0,.851))
  ring(a,Y*.291,Z*.291,.108,'navy',18,8)
  for i in range(4):
   t=tau*(i+.5)/4
   band(a+(Y*cos(t)+Z*sin(t))*.291,Z*cos(t)-Y*sin(t),.115,.118,'pop',9)
  band(a,X,.247,.153,'paint',14);coin(a+X*.084*s,Y*.202*s,Z*.202,'plate',20)
  # cleats and lifeline
  for y in [-.936,.039,.969]:
   u=V((s*(.921 if y!=.039 else .999),y,1.272))
   band(u,Z,.046,.179,'gold',9);band(u+Z*.092,Z,.063,.029,'steel',9)
  arc([(s*x,y,z) for x,y,z in [(.921,-.936,1.328),(.997,-.465,1.184),(.999,.039,1.328),(1.012,.524,1.186),(.921,.969,1.328)]],[.027]*5,'rope',6)
  # lash paddles to the stern
  p=V((s*.412,1.235,.72));d=V((s*.43,.059,.903)).normalized()
  rod(p,p+d*1.42,.051,'wood',10)
  for u,m in [(1.063,'navy'),(1.127,'pop'),(1.191,'navy')]:band(p+d*u,d,.068,.063,m,9)
  w=1.06 if variant else 1
  span(p,p+d*w,[(1.26,(.054,.035)),(1.422,(.139,.055)),(1.671,(.203,.048)),(1.736,(.219,.046)),(1.859,(.236,.043)),(2.063,(.231,.039)),(2.152,(.183,.036)),(2.177,(.071,.032))],['wood','paint','cream','trim','pop','paint','paint'],10,axis=X,k=.69)
  for t in [.48,.61]:band(p+t*d,d,.085,.11,'gold',8)
  if variant:
   # pair of snorkel exhausts
   p=V((s*.689,.986,1.19))
   tube([p,p+Z*.39,p+Z*.51+Y*.08,p+Z*.54+Y*.21],[.099,.099,.103,.104],'gun',10)
   band(p+Z*.54+Y*.228,Y,.123,.113,'steel');band(p+Z*.54+Y*.286,Y,.092,.018,'ink')
 # twin red marine flares, tow rope and life buoy
 block((0,1.384,.926),(.773,.151,.131),'trim')
 for s in [-1,1]:
  block((s*.533,1.534,.936),(.167,.032,.078),'lamp')
  rod((s*.596,1.397,.603),(s*.596,1.576,.603),.132,'gun',12)
  band((s*.596,1.579,.603),Y,.104,.017,'ink',12)
 a=V((0,1.539,1.164));ring(a,X*.38,Z*.38,.134,'cream',24,9)
 for j in range(4):
  t=j*tau/4
  ps=[a+(X*cos(t+i*.18)+Z*sin(t+i*.18))*.38 for i in range(-2,3)]
  tube(ps,.143,'paint',10,axis=Y)
 coin(a+Y*.097,-X*.241,Z*.241,'badge')
 for s in [-1,1]:
  # brass tacks, running lights, forward grapnel
  for i in range(1,5):
   u=hull(.84,.564)[i].lerp(hull(.98,1.076)[i],.81)
   ball((u.x*s,u.y,u.z),.032,'gold',7,4)
  for j in range(3):
   ball((s*(.917+.048*j),-1.127-.018*j,1.183),(.011,.034,.012),'pop',6,4)
  band((s*1.058,-1.381,1.098),Y,.111,.076,'steel',10)
  ball((s*1.058,-1.407,1.098),(.083,.04,.083),'white',9,5)
  for j in range(3):
   rod((s*1.058+(j-1)*.037,-1.442,1.02),(s*1.058+(j-1)*.037,-1.442,1.174),.011,'gun',5)
  ring((s*.579,-1.793,.41),X*.064,Z*.077,.021,'pop',12,5)
 mesh('SharkHull',parent=ride)
