# Two different carcasses on six-blade turbine rims
for front,p,R,w,r in [(True,F,410,157,233),(False,B,495,257,255)]:
 group('FrontWheel' if front else 'RearWheel',p,fork if front else rear)
 profile=[(0,R-22),(.39*w,R-26),(.68*w,R-41),(.89*w,R-73),(.99*w,R-109),(w,r+28),(.94*w,r+6),(.8*w,r-6)]
 spin(p,X,[(-x,y)for x,y in profile[:0:-1]]+profile,'tire',48,False)
 for j in range(26):
  for i in (-2,-1,1,2):
   outer=abs(i)==2;d=copysign(1,i)
   ang=360*(j+.4*outer+.14*d)/26
   q=rot(X,ang);a=radians(ang)
   z=R-(58 if outer else 14)
   slope=d*(34 if outer else 7)
   center=p+q@V((d*w*(.767 if outer else .266),0,z-7))
   orient=q@rot(Y,slope)@rot(Z,d*(-16 if outer else 21))
   box(center,(w*(.478 if outer else .49),R*.132,42 if outer else 36),'lug',7,orient)
 for d in [-1,1]:
  ax=d*X
  tor(p+ax*w,ax,r+19,4,'lug',48,4)
  side=R-r
  outer=R-110
  if not front:tor(p+ax*w,ax,outer-6,3,'edge',48,4)
  for offset in (0,pi):
   rows=[]
   for rad in (r+26,outer-7):
    rows.append([p+ax*(w+1.6)+(Z*cos(t)+Y*d*sin(t))*rad for t in [offset+(i/32-.5)*1.52 for i in range(33)]])
   grid(rows,'rubber',False,False,False,uv=lambda i,j:(i/32,1-j))
   for i in range(5):
    t=offset+1.07+i*.234
    q=rot(X,-d*degrees(t))
    box(p+ax*(w+2)+q@Z*((r+18+outer)*.5),(4,11,25),'sand' if i==2 else 'edge',0,q@rot(X,24*d))
  y=w*.84
  spin(p,ax,[(0,r-4),(y-12,r+4),(y,r+2),(y+6,r-5),(y+6,r-30),(y,r-38),(0,r-42)],['rim','bronze','brass','tang','cream','rim'],48,False)
  # taper each vane and bend into rim
  for i in range(6):
   t=i*60;q=rot(X,t)
   u=p+ax*y*.55
   for l in [0,1]:
    a,b=([(0,-7,61),(0,-34,140)] if l==0 else [(0,-34,133),(0,2,215)])
    beam(u+q@V(a),u+q@V(b),y*.65,47 if l==0 else 38,'coal',7)
   bolt(p+ax*(y+6)+q@Z*(r-16),ax,7)
   bolt(p+ax*(y+6)+q@rot(X,30)@Z*(r-16),ax,7)
  spin(p,ax,[(0,75),(y*.75,75),(y*.81,69),(y*.86,45),(y+19,45)],['ocean','teal','brass','steel'],24)
  if front or d<0:
   o=p+ax*(y+15)
   spin(o,ax,[(-5,141),(1,141),(4,138),(4,99),(1,95),(-5,95)],['coal','chrome','rotor','edge','rim'],36,False)
   for i in range(18):
    q=rot(X,i*20)
    disc(o+ax*5+q@Z*(122+5*(-1)**i),q@Y*7*d,q@Z*7,'rim',6)
    if i%3==0:beam(o+q@Z*38,o+q@(Z*108+Y*21),10,31,'steel',0)
  else:
   o=p+ax*(y+17)
   spin(o,ax,[(-9,143),(2,143),(6,136),(6,75),(12,66)],['steel','brass','ocean','teal'],36)
   for i in range(12):
    q=rot(X,i*30)
    box(o+ax*8+q@Z*104,(6,20,43),'rim',0,q@rot(X,22))
 rod(p-X*(w+64),p+X*(w+64),37,'coal',18,4)
