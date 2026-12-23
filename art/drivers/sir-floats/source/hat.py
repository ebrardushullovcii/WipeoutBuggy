# Open-faced great helm with an inflatable comb and a hinged slotted visor.
group='Helm';offset=Z*H;bn='head'
def shell(rows,c,n=30):
 rings([((0,y,z),X*a,Z*b) for y,z,a,b in rows],c,n,cap=False,k=.84)
shell([(191,3,0,0),(178,3,92,93),(141,2,157,153),(92,8,200,188),(11,11,224,209),(-72,13,224,213),(-115,11,216,209),(-135,6,209,197)],'purple')
shell([(-103,6,212,201),(-119,5,221,208),(-135,3,216,205),(-145,3,202,195),(-140,2,188,188),(-115,3,179,177),(-98,4,150,135),(-91,0,0,0)],['brass','lemon','gold','deep','ink','ink','ink'])
# Rolled cheek guards and visor rivets
for d in [-1,1]:
 path=[(d*x,y,z) for x,y,z in [(191,-102,88),(201,-103,19),(197,-111,-46),(185,-107,-92),(149,-123,-147),(103,-130,-174),(33,-136,-184)]]
 tube(path,[31,32,33,32,31,20,0],'purple',10,Y)
 tube([V(p)-Y*r for p,r in zip(path,[29,31,32,31,29,19,0])],[6,7,7,8,7,6,0],'gold',6,Y)
 rings([((x*d,-37,30),d*Y*r,Z*r) for x,r in [(186,68),(224,64),(238,64),(246,54),(251,42),(258,34),(260,23)]],['deep','gold','lemon','pink','rose','gold'],16)
# Padded gold ridge
tube([(0,y,z)for y,z in [(-159,188),(-123,211),(-56,225),(12,223),(90,204),(157,150),(188,87),(192,14),(175,-64)]],[(18,24),(21,25),(20,21),(17,19),(16,18),(14,18),(13,14),(12,13),(11,10)],'gold',9,X)
group='Visor'
pivot('visor',(0,-41,39),X*145)
def pt(t,h,r=0):
 return V(((222+r)*sin(t),-38-(195+r)*cos(t),46+98*cos(t)+h*(.32+.68*cos(t))))
angles=[-1.48+2.96*i/26 for i in range(27)]
profile_v=[(-47,4),(-43,12),(-32,19),(38,18),(49,11),(52,-5),(40,-12),(-37,-13),(-47,4)]
last=None
for i,t in enumerate(angles):
 row=[vert(pt(t,h,r))for h,r in profile_v]
 if last:
  for j,c in enumerate(['brass','lemon','purple','purple','gold','gold','deep','brass']):
   face([last[j],row[j],row[j+1],last[j+1]],c,[(i/27,0),((i+1)/27,0),((i+1)/27,1),(i/27,1)])
 last=row
for j in range(-5,6):
 t=j*.172
 tube([pt(t+v*.00065,v,18) for v in [-25,-19,18,28]],[5,10,10,4],'ink',7,Y)
for d in [-1,1]:
 tube([pt(d*(1.1+i*.1),0,1)for i in range(6)]+[(d*223,-35,34)],[31,33,33,34,35,35,37],'purple',10,Z)
# Inflatable flamingo's neck passes through the side gap at the hinge.
group='Royal standard';pivot('plume',(-215,20,73),-X*212)
P=[V((x,y,z))for x,y,z in [(-187,23,83),(-246,24,84),(-302,24,78),(-373,24,44),(-431,22,32),(-477,22,49),(-504,21,91),(-499,18,145),(-498,15,192),(-537,12,230),(-593,8,235)]]
pivot('bird',P[6],Z*148,'plume')
w=['plume']*5+[mix('plume','bird',.16),mix('plume','bird',.55),mix('plume','bird',.86)]+['bird']*3
# Round the two big bends without softening the seam at the valve.
radii=[48,57,55,53,52,49,48,46,44,49,54]
for i in [8,7,6,5,4,3,2]:
 p0,p1,p2,p3=P[i-1:i+3]
 P.insert(i+1,(9*(p1+p2)-p0-p3)/16)
 radii.insert(i+1,(radii[i]+radii[i+1])*.5)
 def wt(a):return a.get('bird',0) if isinstance(a,dict) else int(a=='bird')
 v=(wt(w[i])+wt(w[i+1]))*.5
 w.insert(i+1,mix('plume','bird',v) if 0<v<1 else w[i])
tube(P,radii,'pink',14,Y,w)
for d in [-1,1]:
 tube([p+d*Y*(r-1) for p,r in zip(P,radii)],4,'orange',5,Y,w)
bn='plume'
tube([(-246,24,84),(-269,24,81),(-291,24,79)],[60,61,57],['lemon','brass'],14,Y)
bn='bird';group='His Highness'
ball((-605,9,230),(101,89,86),'pink',18,11)
for d in [-1,1]:
 ball((-628,9+d*80,235),(19,11,21),'ink',10,6)
 ball((-633,9+d*90,241),5,'white',7,4)
 tube([(-622,9+d*79,262),(-608,9+d*78,267),(-593,9+d*78,264)],[2,5,0],'wine',6,Y)
tube([(-656,9,227),(-691,9,216),(-721,9,206),(-734,9,176),(-732,9,146),(-718,9,127)],[46,47,37,30,19,0],['cream','cream','ink','ink','ink'],12,Y)
# Tiny five-point coronet
offset+=V((-587,9,301))
body([(-14,51,51),(0,62,62),(10,62,62),(34,68,68),(40,64,64)],['brass','lemon','gold','brass'],20)
for i in range(5):
 a=tau*i/5;D=V((sin(a),-cos(a),0))
 tube([D*r+Z*z for r,z in [(54,27),(61,47),(77,85)]],[(38,12),(30,11),(6,7)],'gold',8,Z.cross(D))
 ball(D*77+Z*85,11,'lemon',7,4)
 ball(D*68+Z*24,10,'rose',7,4)
