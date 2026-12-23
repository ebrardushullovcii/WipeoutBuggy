ran.seed(8117)
# Sandstone has an overhanging rim, slumped foot and thin bands of iron.
for i in range(6):
 b=Batch();n=13
 axes=[polar((k+rand(-.28,.28))*tau/n)*rand(.82,1.14) for k in range(n)]
 rows=[];colors=[];tilt=polar(rand(0,tau))*rand(.05,.29)
 for z0,r,c in [(-.48,1.22,'803d3b'),(.08,1.21,'ab4630'),(.26,1,'c14c2f'),(.31,.94,'9f3827'),(.33,.95,'e66a38'),(.49,.94,'df6134'),(.51,.9,'ff9e48'),(.54,.88,'c44d2a'),(.71,.87,'ec7741'),(.73,.85,'952e29'),(.78,.83,'b9432d'),(.8,.95,'f07b42'),(.95,.92,'db6038'),(1,.76,'ffac59')]:
  rows.append([v*r*rand(.976,1.024)+tilt*z0+Z*(z0+.033*v.x+.012*sin(k*2.1+i)) for k,v in enumerate(axes)])
  colors.extend([rgb(c)*rand(.77,1.06) for v in axes])
 b.rows(rows,colors,False,True,True);assembly('Ironstone %d'%i,b,stone)
def mesa(p,r,h,group=cliff):
 return put('Ironstone %d'%ran.randrange(6),group,p,rand(0,tau),(r,r*rand(.78,1.22),h))
def tuff(p,r,h):return put('Tuff %02d'%ran.randrange(8),cliff,p,rand(0,tau),(r,r*rand(.8,1.3),h))
# Clearance includes both branches at the forks, the sand shoulders and the flight fans.
ss=np.arange(-36,L+32,.65)
px,py,_=line(ss)
margin=shoulder(ss)+6
for lip,*_ in jumps:
 margin=np.maximum(margin,42*window(lip-22,lip+65,ss,14))
for ii in range(2):
 ll=np.arange(0,cutlen(ii),.65)
 xx,yy,_=short(ii,ll)
 px=np.r_[px,xx];py=np.r_[py,yy];margin=np.r_[margin,shortcut_width(ii,ll)+5]
def free(p,r):
 return np.min((px-p.x)**2+(py-p.y)**2-(margin+r)**2)>0
def plant(kind,j,c,p,t,r):
 o=put('%s_%02d_LOD0'%(kind,j),c,p,t,r)
 o['plant']=kind
 return o
# Concentrate the heavy silhouettes in a few groves. Most of the outside edge stays open.
for d,side in [(41,-1),(190,1),(255,1),(468,-1),(547,1),(701,-1),(873,1),(947,-1),
               (1138,1),(1340,1),(1539,-1),(1812,1),(1879,-1)]:
 dry=d>950
 for j in range(12 if dry else 9):
  a=d+rand(-13,13)
  p=beside(a,side*rand(25,40),-.32)
  if p.z<.4 or not free(p,1.1):continue
  plant('Saguaro' if dry else 'Palm',ran.randrange(3 if dry else 5),green,p,rand(0,tau),rand(.73,1.45))
 for j in range(18):
  p=beside(d+rand(-16,16),side*rand(19,32),-.12)
  if p.z<.2 or not free(p,-4):continue
  kind='Agave' if dry else ('Heliconia' if j%3 else 'Myrtle')
  plant(kind,ran.randrange(4 if kind=='Myrtle' else 6),low,p,rand(0,tau),rand(.79,1.73))
# Light verge planting on the landward part of the shoulder, clear of jump lines.
for side in [-1,1]:
 for j,d in enumerate(np.arange(-25,L+12,6.5)):
  if any(abs(d-l-19)<57 for l,*_ in jumps):continue
  if side<0 and any(a-9<d<b+9 for a,b in cuts):continue
  if j%2==0 and abs(float(bank(d)))>.059 and bank(d)*side>.044:
   place('Bend %d'%int(bank(d)<0),d,side*(racing(d)+1.65),r=1.34,t=-bank(d)*3)
  elif j%5==1:
   place('Course stake',d,side*(racing(d)+.85),r=1.16)
  if j%8==3:place('Sail %d'%ran.randrange(3),d,side*(racing(d)+1.3),r=1.4,t=pi*(side<0))
  if ran.random()<.49:continue
  for k in range(ran.randint(2,5)):
   a=d+rand(-3,3);p=beside(a,side*(width(a)+rand(1.1,5.8)),-.06)
   if p.z<.06:continue
   kind=pick(['Oats','Agave','Agave']) if d>990 else pick(['Oats','Poppy','Dune','Dune'])
   plant(kind,ran.randrange({'Agave':6,'Poppy':7,'Dune':14,'Oats':4}[kind]),low,p,rand(0,tau),rand(.71,1.33) if kind!='Agave' else rand(.44,.91))
# Distant towers of eroded stone. Leave clear, open ground between rock groups.
for d,side in [(92,-1),(217,1),(516,1),(763,-1),(885,1),(968,-1),(1112,1),
               (1255,1),(1330,-1),(1395,1),(1544,-1),(1587,1),(1760,-1),(1836,1),(1915,-1)]:
 for i in range(11):
  q=beside(d+rand(-24,24),side*rand(45,83),-5)
  r=rand(5,14)
  if free(q,r*1.78):
   (mesa if d>900 else tuff)(q,r,rand(16,44) if d>900 else rand(10,29))
# Two red arches frame the full launch and landing envelopes. High stones never descend into flight.
for d in [1641,1708]:
 for side in [-1,1]:
  for j in range(6):
   p=at(d,side*rand(51,59),-31)+fwd(d)*rand(-6,6)
   mesa(p,rand(5,8.8),rand(55,69))
  for j in range(5):
   mesa(at(d,side*(50-8.8*j),15+j*1.8),rand(7.9,9.44),rand(9,14))
 mesa(at(d,0,22),10.45,14)
# Cataract • staggered wall of falls beyond the north wing
for i in range(26):
 p=V((307+4.4*i,rand(57,62),-4));r=rand(6.8,10)
 tuff(p,r,rand(39,55) if abs(p.x-358)>25 else 43)
b=Batch()
for k in range(89):
 x0=331+.65*k;dy=rand(-.25,.25)
 rows=[];cs=[]
 for u in np.linspace(0,1,23):
  y0=53+dy-(17.5 if 336<x0<356 else 9.5)*sqrt(u)
  z0=39.9-41*u
  rows.append([(x0+v,y0+.28*sin(5*v+3*u),z0) for v in [-.43,-.09,.42]])
  cs.extend([pick(['4bdfed','8eeffd','19b9e1']) if .03<u<.89 else 'daffff']*3)
 b.rows(rows,cs)
 for n in range(6):
  p=V((x0+rand(-.77,.77),rand(34,40),rand(-.2,2.62)))
  b.ball(p,(rand(.49,1.23),rand(.75,1.3),rand(.68,2.2)),'c5ffff',8,5)
b.save('Glass Falls • curtain',spray,sea)
b=Batch()
for j in range(154):
 q=V((rand(335,359),rand(33,39),rand(1,12)));r=rand(.04,.18)
 b.ball(q,(r,r,r*1.27),'e2ffff',6,4)
for j in range(42):
 q=V((rand(331,388),rand(49,52),rand(39.3,40.2)));r=rand(.23,.75)
 b.ball(q,(r*1.8,r,r*.78),'ceffff',8,4)
b.save('Glass Falls • spray',spray,sea)
for d,u in [(222,32),(724,43)]:
 p=beside(d,u,-.53)
 if free(p,8):put('Sunbreak Light',hardware,p,yaw(d),1.21)
for x0,y0,t0,r in [(174,36,-.4,1.25),(448,-83,.58,1.39),(517,36,.49,1.08),(126,64,.9,1.19)]:
 p=V((x0,y0,.1))
 if terrain(x0,y0)<.22 and free(p,11*r):put('Reef runner • landing ship',hardware,p,t0,r)
for j in range(28):
 p=at(rand(12,924),rand(-59,56),rand(9,32));bird=put('Tern %d'%(j%3),sky,p,rand(0,tau),rand(.9,2.18))
 for frame in range(1,290,12):
  a=tau*(frame-1)/288
  bird.location=p+V((19*sin(a),14*(1-cos(a)),1.6*sin(2*a)))
  bird.rotation_euler.z=a+pi/2
  bird.keyframe_insert('location',frame=frame);bird.keyframe_insert('rotation_euler',frame=frame)
 for fc in bird.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
  fc.modifiers.new(type='CYCLES')
# Glimpses of palms above the falls and on the far shoulders of the reception.
for d,side in [(374,1),(420,-1),(449,1),(1097,1),(1702,-1)]:
 for k in range(8):
  a=d+rand(-9,9)
  p=beside(a,side*(width(a)+rand(10,19)),-.33)
  if p.z<.3 or not free(p,1.1):continue
  plant('Palm' if d<950 else 'Saguaro',k%(5 if d<950 else 3),green,p,rand(0,tau),rand(1.1,1.71))
for d in [352,432,977,1068,1620,1730]:
 for side in [-1,1]:
  for j in range(7):
   l=d+rand(-6,6);p=beside(l,side*(width(l)+rand(1.5,6.7)),-.14)
   if p.z>.35:plant('Heliconia' if d<950 else 'Agave',j%6,low,p,rand(0,tau),rand(1.04,1.74))
# Whitecaps, especially below the jumping line
b=Batch()
for j in range(3800):
 x0=rand(-70,790);y0=rand(-180,365)
 if terrain(x0,y0)>-.19:continue
 p=V((x0,y0,.096));r=rand(.25,2.88)
 b.add([p-X*r,p+Y*.119,p+X*r,p-Y*.052],[(0,3,2,1)],pick(['a6ffff','7adff3','8effff']))
b.save('Wind chop',spray,sea)
