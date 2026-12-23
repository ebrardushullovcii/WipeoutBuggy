# Swept crown, rolled bangs and a ponytail through the core of a tape roll
group='Hair'
ball((0,45,54),(199,166,175),'hair',24,14)
for d,side in [(-1,'.R'),(1,'.L')]:
 for i in range(4):
  path=[(d*x,y,z)for x,y,z in [(126-i*23,84+i*10,115),(139-i*24,110+i*15,47),(154-i*26,96+i*23,-14),(146-i*27,75+i*25,-80),(123-i*18,77+i*21,-139)]]
  tube(path,[48,57,49,36,0],'hair',9,V((d,-1,0)))
 pivot('curl'+side,(d*153,-77,102),-Z*106)
 path=[V((d*x,y,z))for x,y,z in [(136,-45,140),(156,-80,90),(163,-89,33),(168,-90,1),(167,-91,-36),(155,-83,-61)]]
 tube(path,[42,36,29,22,15,0],'hair',11,Y)
 tube([a-Y*b for a,b in zip(path,[38,34,28,21,14,0])],[0,6,5,4,2,0],'orange',6,X)
bn='head'
for i in range(4):
 path=[V((x+i*23,y+i*9,z+i*5))for x,y,z in [(5,-98,168),(-27,-122,140),(-64,-146,109),(-102,-139,96),(-133,-107,85),(-172,-85,57)]]
 tube(path,[34,43,31,24,19,0],'hair',10,Y)
 if i in (0,2):tube([a-Y*b for a,b in zip(path,[32,42,31,23,18,0])],[0,7,7,5,3,0],'orange',5,X)
tube([(18,-106,132),(82,-134,119),(115,-121,113),(140,-100,94),(162,-65,66)],[31,33,29,24,0],'hair',10,Y)
group='Shop goggles'
body([(103,204,194,19),(114,210,198,19),(152,206,193,19),(165,194,181,19)],['gum','pants','yellow'],26,cap=False)
for d in [-1,1]:
 Q=R('Z',d*21)@R('X',-23)
 C=V((d*84,-155,150))
 def lens(a,b,c):return C+Q@V((d*a,b,c))
 rings([(lens(0,y,0),Q@X*r,Q@Z*(r*.82))for y,r in [(25,73),(0,84),(-16,86),(-24,82),(-29,74),(-33,70),(-31,62)]],['ink','gum','yellow','gum','deep','steel'],22,k=.73)
 disc(lens(0,-34,0),Q@X*65,Q@Z*54,3,'glass',24)
 for a in [0,pi]:
  ball(lens(74*cos(a),-29,0),8,'steel',7,4)
tube([(-27,-185,149),(0,-195,153),(27,-185,149)],16,'ink',10,Z)
tube([(-22,-190,153),(0,-195,153),(22,-190,153)],22,'stripe',12,Z)
group='Tape dispenser'
C=V((-228,29,93))
pivot('roll',C,-X*80)
Q=R('Y',19)@R('Z',18)
A=Q@X;B=Q@Y;D=Q@Z
tube([(-98,53,36),(-156,48,65),C,C-A*71],[73,70,65,63],'hair',12,Y)
# hollow core cut into the layers of a caution tape roll
rings([(C+t*A,B*r,D*r) for t,r in [(-61,69),(-62,107),(-57,117),(-49,120),(47,120),(56,117),(60,110),(60,69),(-61,69)]],['steel','cream','lemon','stripe','lemon','cream','steel','ink'],32,cap=False)
group='Ponytail'
pivot('pony',C-A*50,-X*135,'roll')
for i in range(6):
 a=i*tau/6
 path=[V((x,y+sin(a)*r,z+cos(a)*r))for x,y,z,r in [(-260,15,105,25),(-329,8,129,41),(-395,9,132,56),(-455,11,110,62),(-513,19,69,58),(-554-i*7,36,51,53),(-575-10*i,51,66,48),(-594-14*i,58,112+6*i,53)]]
 tube(path,[29,43,49,48,40,27,13,0],'hair',11,Y)
 if i in [0,2,4]:
  tube([p+V((0,sin(a),cos(a)))*r for p,r in zip(path,[27,42,48,47,39,25,12,0])],[0,7,8,9,6,4,3,0],'orange',6,X)
# Unspooling tail, striped on both sides
group='Tape'
pivot('ribbon',(-237,-77,71),-X*117,'roll')
centres=[(-224,-76,86),(-242,-95,38),(-271,-100,4),(-321,-99,-18),(-387,-84,-34),(-449,-38,-56),(-511,-9,-81),(-588,-3,-83),(-647,-32,-61),(-698,-58,-27)]
for d in [-1,1]:
 rows=[]
 for i,p in enumerate(centres):
  a=V(p)+Y*d*2
  x=norm(V(centres[min(i+1,9)])-V(centres[max(0,i-1)]))
  side=x.cross(Y).normalized()
  row=[vert(a+side*w)for w in [-45,45]]
  if i:
   face(rows[-1]+row[::-1],'stripe',[((i-1)/9,0),((i-1)/9,1),(i/9,1),(i/9,0)],d>0)
  rows.append(row)
# A six point ring at the heel, open jaw and a wrapped handle
offset=Z*0;group='Spanner';bn='spanner'
bind[bn]=(V((0,0,0)),Z*220,'hand.L')
body([(-122,26,13),(-76,24,15),(67,24,14),(137,29,15),(170,36,16)],'steel',10,k=.55)
body([(-85,26,16),(-73,28,18),(-37,27,18),(47,27,18),(74,27,18),(87,26,16)],['ink','gum','stripe','tape','ink'],12,k=.6)
for i in range(3):
 tube([(x,0,z+13*i)for z,x in [(79,-25),(95,26)]],8,'gum',6,Y)
loop([V((39*cos(a),0,39*sin(a)-129))for a in [tau*i/6 for i in range(6)]],14,'steel',8,Y)
for d in [-1,1]:
 tube([(d*x,0,z) for x,z in [(0,152),(26,156),(46,181),(52,215),(47,236),(35,254)]],[(17,23),(18,25),(18,21),(17,18),(16,14),(12,5)],'steel',9,Y,k=.53)
tube([(x,-1,z) for x,z in [(-39,155),(0,154),(39,157)]],26,'stripe',10,Y)
# A spare, hanging from its own tab. Pressed steel repair patch across one lens.
group='Supply'
C=V((119,-130,454));pivot('spare',C,-Y*70,'pelvis')
Q=R('Z',34)
A=Q@X;B=Q@Y
rings([(C+B*t,A*r,Z*r) for t,r in [(29,34),(30,55),(27,60),(22,61),(-22,61),(-27,60),(-29,56),(-30,34),(29,34)]],['steel','cream','gum','stripe','gum','cream','steel','ink'],28,cap=False)
tube([C+B*y+Z*z for y,z in [(35,32),(24,20),(6,21),(-36,26),(-37,65),(-32,89)]],[(14,5)]*6,'boot',8,A,k=.42)
ball(C-B*40+Z*53,9,'gold',9,6)
bn='head';group='Lens repair';offset=Z*H-Y*11
Q=R('Z',-21)@R('X',-23)
C=V((-84,-155,150))
for d in [-1,1]:
 tube([C+Q@V((-51+x,-41-4*d,-35+x*d)) for x in [-27,-13,19,27]],[(10,3)]*4,'tape',8,Q@V((1,0,-d)),k=.38)
# Safety wire around the tool handle and a red jaw insert
bn='spanner';offset=Z*0;group='Spanner'
body([(90,30,19),(103,29,19),(113,30,21),(132,32,22)],['tape','orange','tape'],14,k=.64)
for d in [-1,1]:
 tube([(d*x,0,z)for x,z in [(46,186),(51,205),(50,220)]],[(19,21),(20,21),(18,19)],'tape',10,Y,k=.58)
 ball((d*47,-18,204),(7,5,7),'gold',7,5)
