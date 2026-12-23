group='Holiday hair'
ball((0,45,58),(194,159,132),'hair',22,12)
for i in range(-5,6):
 t=i*.26
 path=[(sin(t)*r,21+cos(t)*r,z)for r,z in [(157,97),(164,57),(163,6),(164,-42),(160,-78),(177,-93)]]
 tube(path,[38,44,43,33,24,0],'hair',9,V((sin(t),cos(t),0)))
for d in [-1,1]:
 for i in range(3):
  path=[(d*x,y+i*24,z-i*11)for x,y,z in [(153,-86,110),(165,-77,70),(173,-80,43),(171,-96,25),(173,-78,8)]]
  tube(path,[23,29,24,15,0],'hair',9,X)
for i in range(4):
 path=[(x+i*32,y-6*i,z+i*7)for x,y,z in [(-119,-78,135),(-104,-106,119),(-98,-132,108),(-105,-152,101),(-131,-144,101)]]
 tube(path,[20,22,20,15,0],'hair',9,Y)
group='Sun hat'
pivot('hat',(0,0,127),Z*93)
def wave(v,t,i):
 v.z+=(12*sin(3*t-.4)-8*cos(2*t-1)+11*sin(t+.15))*(.22+.78*min(1,max(0,(v.length-183)/110)))
 return v
body([(107,191,183),(118,209,192),(140,215,197),(173,201,178),(217,189,169),(245,181,153),(260,171,149),(269,148,131),(275,118,110),(269,73,71),(262,20,18)],'straw',34,extra=wave)
body([(117,197,189),(102,222,209),(96,244,234),(88,273,254),(76,295,278),(77,305,283),(88,308,286),(98,300,278),(107,274,257),(113,249,227),(131,201,186)],['gum','gum','straw','straw','teal','teal','lemon','straw','straw','straw'],40,extra=wave,cap=False)
body([(125,216,199),(136,218,200),(181,206,183),(191,201,181)],['deep','suit','teal'],32,cap=False,extra=wave)
for d in [-1,1]:
 for j in range(2):
  p=V((d*151,93-j*68,216))
  Q=R('Z',d*(110+j*14))@R('X',-19)
  ball(p,(17,15,17),'gold',8,6,Q)
  ball(p+Q@(-Y)*9,(11,11,11),'boot',8,6,Q)
# The glasses are perched above their own tan lines.
group='Sunglasses'
for d in [-1,1]:
 C=V((d*88,-180,191));Q=R('Z',d*23)@R('X',-13)@R('Y',-d*5)
 def at(x,y,z):return C+Q@V((d*x,y,z))
 rings([(at(0,y,0),Q@X*(79*r),Q@Z*(61*r))for y,r in [(11,.92),(5,1),(-10,1),(-17,.95),(-17,.85)]],['wine','red','rose','cream'],28,k=.75)
 disc(at(0,-19,0),Q@X*69,Q@Z*53,4,'glass',26)
 tube([at(67,-5,29),at(75,21,30),at(111,63,26),at(126,125,21),at(119,189,-4)],[9,9,8,7,8],'red',9,Z)
 ball(at(68,-16,11),6,'gold',7,4)
tube([(-33,-220,205),(-18,-225,210),(0,-225,213),(18,-225,210),(33,-220,205)],9,'red',9,Z)
group='Lost map'
# Accordion panels with a convex fold on the free edge. Print on both faces.
pivot('map',(-190,11,154),-X*170,'hat')
pivot('fold',(-461,1,124),-X*191,'map')
cols_map=[(-186,12,158,51),(-242,9,148,66),(-306,-18,128,80),(-383,26,112,101),(-464,-3,126,107),(-536,-51,149,106),(-613,-6,171,129),(-696,33,166,135),(-752,5,135,131)]
for d in [-1,1]:
 rows=[]
 for i,(x,y,z,h) in enumerate(cols_map):
  w='map' if i<=3 else mix('map','fold') if i==4 else 'fold'
  row=[]
  for j in range(5):
   v=j*.5-1
   row.append(vert((x-v*8,y+v*17+v*v*13+2*d,z+v*h),w))
   if i and j:
    lo=1-i/8;hi=lo+.125;a=j/4;b=a-.25
    face([row[j-1],rows[-1][j-1],rows[-1][j],row[j]],'map',[(lo,b),(hi,b),(hi,a),(lo,a)],d>0)
  rows.append(row)
for j in (2,4,6):
 x,y,z,h=cols_map[j]
 bn='map' if j<=4 else 'fold'
 tube([(x+8,y-4,z-h),(x,y,z),(x-8,y+30,z+h)],2,'cream',5,X)
