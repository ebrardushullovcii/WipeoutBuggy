offset=H*Z;bn='head';group='Face'
def pivot(k,p,axis,parent='head'):
 global bn
 bn=k;bind[k]=(V(p)+offset,V(p)+offset+axis,parent)
def cheeks(v,t,i):
 x=abs(v.x);z=v.z
 if abs(t)<1.53:
  v.y+=-18*exp(-((x-124)/41)**2-((z+47)/33)**2)+4*exp(-((x-86)/14)**2-((z+65)/18)**2)
 return v
body(profile,'face',48,vs=[(r[0]+181)/363 for r in profile],extra=cheeks)
ball((0,-188,-32),(30,28,21),'nose',14,8)
ball((-5,-212,-26),(11,4,5),'tan',8,4)
for d in (-1,1):
 ball((d*16,-207,-43),(6,4,4),'line',7,4)
 ball((d*193,-32,-49),(29,27,43),'tan',10,6)
# Studio bob with pointed locks, asymmetrical swept fringe and hot pink streaks
group='Hair'
pivot('bob',(0,42,25),-Z*123)
ball((0,42,-31),(211,172,171),'hair',22,13,k=.88)
for i in range(-5,6):
 t=i*.25
 x=sin(t);y=cos(t)
 pts=[V((x*r,22+y*r,z))for r,z in [(168,36),(184,-15),(191,-78),(195,-123),(211,-155),(241,-165)]]
 tube(pts,[(41,46),(43,48),(43,51),(36,47),(25,36),(0,0)],'hair',10,V((x,y,0)))
 if abs(i) in (3,4):
  tube([p+V((x,y,0))*r for p,r in zip(pts,[33,42,43,36,25,0])],[0,6,9,7,5,0],'fire',6,Z)
for d,side in [(-1,'.R'),(1,'.L')]:
 pivot('lock'+side,(d*161,-87,49),-Z*128)
 path=[V((d*x,y,z)) for x,y,z in [(146,-100,80),(165,-112,46),(177,-112,1),(192,-107,-49),(199,-97,-95),(216,-83,-128),(248,-73,-133)]]
 tube(path,[31,32,33,26,22,15,0],'hair',10,Y)
 tube([p-Y*r for p,r in zip(path,[28,32,33,26,22,15,0])],[0,7,8,7,6,3,0],'fire',6,X)
bn='head'
for i in range(3):
 p=[V((x-i*24,y+i*8,z-i*6)) for x,y,z in [(81,-144,126),(52,-171,102),(18,-182,83),(-24,-185,73),(-65,-172,74),(-104,-163,83)]]
 tube(p,[(16,16),(24,31),(24,29),(22,23),(18,14),(0,0)],'hair',10,Y)
 if i==0:tube([a-Y*b for a,b in zip(p,[14,24,24,22,18,0])],[0,6,7,5,2,0],'fire',6,Z)
group='Expression'
for d,side in [(-1,'.R'),(1,'.L')]:
 C=V((d*80,-167,2));Q=R('Z',d*22)
 def at(x,y,z):return C+Q@V((d*x,y,z))
 pivot('eye'+side,C,Z*32)
 # Crescent eyelids lifted at the outside
 tube([at(-49,5,-10),at(-32,-12,4),at(-10,-15,11),at(12,-15,12),at(33,-10,6),at(45,-7,-3),at(60,9,3)],[0,5,8,9,9,6,0],'lash',9,Y)
 for j in range(3):
  tube([at(23+j*8,-12+j*2,10-j*5),at(37+j*8,-14+j*2,14-j*5),at(44+j*10,-13+j*2,25-j*7)],[4,5,0],'lash',6,Y)
 pivot('brow'+side,at(0,0,47),Z*25)
 h=5*d
 tube([at(-46,7,40+h),at(-31,0,51+h),at(-5,-5,60+h),at(14,0,61+h),at(43,5,46+h)],[1,9,10,8,0],'brow',9,Y)
 bn='head'
 # Foil stars on the cheeks
 Q=R('Z',d*38)
 for x,z,r in [(132,-55,13),(153,-38,6),(111,-65,5)]:
  p=V((x*d,-173+(x-111)*.75,z))
  for i in range(8):
   def tip(j):
    a=j*pi/4
    return p+(Q@X*cos(a)+Z*sin(a))*r*(.32 if j%2 else 1)
   face([vert(p-Q@Y*2),vert(tip(i)),vert(tip(i+1))],'lemon' if r>6 else 'mint')
