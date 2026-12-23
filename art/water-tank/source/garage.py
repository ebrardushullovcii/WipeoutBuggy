# ---------- the throat: drive-thru wash and repair bay along Y
start()
HW,AL,CE=4.4,6.9,6.35
for s in(-1,1):
 n=-X*s
 for y0,y1,x in [(-11.9,-5.2,HW),(5.2,11.9,HW),(-5.2,5.2,AL)]:
  k=3 if x==HW else 4;yc=(y0+y1)/2;L=y1-y0
  tiles((s*x,yc,.25),n,L,.5,blue,k,1);tiles((s*x,yc,.75),n,L,.5,hazard,k*2,1)
  tiles((s*x,yc,2.35),n,L,2.7,mint,k,1);tiles((s*x,yc,3.8),n,L,.2,ivory,k,1);tiles((s*x,yc,(3.9+CE)/2),n,L,CE-3.9,ivory,k,1)
 for j in(-1,1):
  # end walls of the bay and door pockets
  tiles((s*(HW+AL)/2,j*5.2,CE/2),-Y*j,AL-HW,CE,mint,1,2)
  box((s*(HW+.05),j*5.2,CE/2),(.5,.5,CE),orange,.08);box((s*(HW+.05),j*5.2,.35),(.62,.62,.7),blue,.08)
  tiles((s*HW,j*11.0,7.6),n,1.8,2.6,blue,1,1)
  for y in(7.4,9.6):box((s*(HW-.02),j*y,3.15),(.24,.36,CE),orange,.05)
  # guide lights, chasing towards the bay
  for i in range(5):box((s*(HW-.06),j*(5.9+i*.98),1.22),(.1,.62,.14),warm,.0)
for j in(-1,1):
 tiles((0,j*10.05,7.6),Y*j,HW*2,2.6,blue,3,1)
 sticker((0,j*11.9,7.62),-Y*j,HW*2,2.7,blue);sticker((0,j*11,8.95),-Z,HW*2,1.9,blue)
# ceiling
for y0,y1,x in [(-10.05,-5.2,HW),(5.2,10.05,HW),(-5.2,5.2,AL)]:
 for i in range(3):
  for k in range(3):
   cx=-x+2*x*(i+.5)/3;cy=y0+(y1-y0)*(k+.5)/3
   b=len(vs);w=x/3;h=(y1-y0)/6;vs.extend([V((cx-w,cy+h,CE)),V((cx+w,cy+h,CE)),V((cx+w,cy-h,CE)),V((cx-w,cy-h,CE))]);face([b,b+1,b+2,b+3],deep,[(0,0),(1,0),(1,1),(0,1)],False)
for y in(-7.4,7.4,-9.6,9.6,-3.4,3.4):box((0,y,CE-.12),((AL if abs(y)<5 else HW)*2,.36,.24),orange,.05)
for x in(-2.6,2.6):
 for y in(-8.5,-6.2,6.2,8.5,-1.7,1.7) :
  box((x,y,CE-.1),(.8,1.9,.16),blue,.03);box((x,y,CE-.19),(.6,1.7,.06),warm)
# window up into the water
ring((0,0,CE-.02),Z,2.05,.26,gold,32,8);sticker((0,0,CE-.05),-Z,4.0,4.0,wside,True,32);pins((0,0,CE-.24),-Z,2.05,12,.09,blue)
for t in(0,pi/2):box((0,0,CE-.05),(4,.16,.12),blue,0,(X*cos(t)+Y*sin(t),Y*cos(t)-X*sin(t),Z))
# floor: tread plate, lane lines, repair spot
for i in range(4):
 for k in range(9):
  x=-HW+HW*2*(i+.5)/4;y=-9+18*(k+.5)/9;sticker((x,y,.045),Z,HW/2,2,tread)
for s in(-1,1):
 for k in range(5):sticker((s*(HW+AL)/2,-4.16+k*2.08,.045),Z,AL-HW,2.08,tread)
 for k in range(9):
  if abs(-8+k*2)<3.4:continue
  sticker((s*3.35,-8+k*2,.055),Z,.22,1.5,yellow)
rod((0,0,.03),(0,0,.075),3.45,hazard,40,.02);rod((0,0,.05),(0,0,.085),2.95,blue,40);sticker((0,0,.09),Z,4.6,4.6,wrench,True,40)
b=len(vs)
# bay furniture, all outside the 7.2 m lane
box((-6.5,0,3.0),(.5,3.4,2.5),blue,.08);sticker((-6.24,0,3.0),X,3.2,2.3,tools)
box((6.55,0,3.3),(.5,2.6,2.2),blue,.1);sticker((6.29,0,3.3),-X,2.3,1.95,screen)
box((-6.3,0,.85),(1.0,3.6,1.0),red,.09);box((-6.3,0,1.4),(1.14,3.8,.14),pine,.03)
for i in range(3):
 for z in(.62,1.05):box((-5.78,-1.15+i*1.15,z),(.06,.95,.34),orange,.02);box((-5.73,-1.15+i*1.15,z+.06),(.05,.4,.06),steel)
for z in(.28,.74,1.2):ring((6.15,.5,z),Z,.52,.24,rub,18,7);
rod((6.15,.5,.1),(6.15,.5,1.3),.24,steel,12)
for y,c in((-.55,orange),(-1.35,aqua)):
 rod((6.3,y,.05),(6.3,y,1.15),.38,c,14,.04)
 for z in(.4,.8):rod((6.3,y,z-.04),(6.3,y,z+.04),.41,blue,14)
# arm plinths and brush heads
for s,y in((-1,2.9),(1,2.9)):rod((s*5.75,y,.04),(s*5.75,y,.9),.62,blue,16,.06);rod((s*5.75,y,.9),(s*5.75,y,1.0),.56,gold,16)
for s in(-1,1):rod((s*5.55,-3.7,5.3),(s*5.55,-3.7,CE),.4,blue,14,.05);rod((s*5.55,-3.7,.04),(s*5.55,-3.7,.3),.6,blue,14,.05)
gar=finish('HT_S0123_Garage',O,base)
# ---------- moving parts
DOORS=[]
for nm,s in(('In',1),('Out',-1)):
 for part,y,z0,h in(('Upper',-11.65,2.9,2.95),('Lower',-11.2,0.05,2.9)):
  start();k=mark()
  box((0,y,z0+h/2),(8.5,.2,h),rub,.03)
  box((0,y-.02,z0+(h-.18 if part=='Upper' else .18)),(8.5,.34,.36),red,.06)
  for i in range(6):
   w=1.34;x=-3.5+i*1.4;zc=z0+(h-.36)/2+(0 if part=='Upper' else .36);hh=h-.42
   box((x,y-.14,zc),(w,hh,.28),ivory,.1,(X,Z,-Y),.3)
  if s<0:spin(k,180)
  o=finish(f'HT_S0123_Door_{nm}_{part}',(0,y*s,z0),base);DOORS.append(o)
  o['Travel']='Local +Z. Closed 0 m, open '+('+2.50 m' if part=='Upper' else '+5.60 m');o['open_z']=2.50 if part=='Upper' else 5.60
ARMS=[]
for nm,s in(('Left',-1),('Right',1)):
 p0=V((s*5.75,2.9,1.0));c1=orange if s<0 else aqua
 start();rod(p0,p0+Z*.3,.5,c1,16,.05)
 for i in(-1,1):box(p0+Z*.75+Y*i*.32,(.62,.16,1.0),c1,.05)
 rod(p0+Z*.95-Y*.5,p0+Z*.95+Y*.5,.2,steel,12)
 t=finish(f'HT_S0123_Arm_{nm}_1_Turret',p0,gar);p1=p0+Z*.95
 start();box(p1+Z*1.05,(.36,.4,2.1),c1,.07);rod(p1-Y*.24,p1+Y*.24,.36,blue,16,.04);p2=p1+Z*2.1;rod(p2-Y*.3,p2+Y*.3,.32,blue,16,.04)
 for z in(.6,1.5):box(p1+Z*z,(.42,.46,.14),ivory,.02)
 rod(p1+Z*.3-X*s*.3,p1+Z*1.6-X*s*.3,.08,steel,8);rod(p1+Z*.3-X*s*.3,p1+Z*1.0-X*s*.3,.13,red,8)
 u=finish(f'HT_S0123_Arm_{nm}_2_Upper',p1,t)
 start();box(p2+Z*.9,(.3,.32,1.7),ivory,.06);box(p2+Z*.9,(.34,.36,.5),c1,.04);rod(p2-Y*.34,p2+Y*.34,.16,gold,12);p3=p2+Z*1.75;ball(p3,.24,blue,12,7)
 f=finish(f'HT_S0123_Arm_{nm}_3_Fore',p2,u)
 start()
 if s<0: # impact wrench
  rod(p3,p3+Z*.5,.26,red,14,.05);rod(p3+Z*.5,p3+Z*.72,.17,steel,12);rod(p3+Z*.72,p3+Z*.98,.2,gold,6);
 else:  # welding torch
  rod(p3,p3+Z*.35,.2,blue,12,.04);rod(p3+Z*.35,p3+Z*.85,.14,yellow,12,0,.09);rod(p3+Z*.85,p3+Z*.95,.07,steel,8);ball(p3+Z*1.0,.09,cool,8,5)
 w=finish(f'HT_S0123_Arm_{nm}_4_Tool',p3,f)
 # parked: folded back against the bay wall
 u.rotation_euler.y=radians(s*4);f.rotation_euler.y=radians(-s*158);w.rotation_euler.y=radians(s*18)
 for o,ax in((t,'Z yaw'),(u,'Y shoulder'),(f,'Y elbow'),(w,'Y wrist, Z tool spin')):o['Pivot']='Local '+ax
 ARMS.append((t,u,f,w))
BRUSH=[]
for nm,s in(('Left',-1),('Right',1)):
 start();p=V((s*5.55,-3.7,.3));rod(p,p+Z*5.0,.2,steel,10)
 for i in range(8):
  z=.45+i*.6;n=20;c=[aqua,ivory,red][i%3] 
  rows=[[p+Z*(z+h)+(X*cos(tau*(j+.3*i)/n)+Y*sin(tau*(j+.3*i)/n))*(r*(1 if j%2 else .72)) for j in range(n)] for h,r in[(-.27,.55),(-.1,.98),(.13,.98),(.28,.5)]]
  join(rows,c,n,False)
 o=finish(f'HT_S0123_Brush_{nm}',p,gar);o['Pivot']='Local Z, spin while a car is in the bay';BRUSH.append(o)
