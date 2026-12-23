offset=H*Z;bn='head';group='Face'
def cheeks(v,t,i):
 x=abs(v.x);z=v.z
 if abs(t)<1.53:
  v.y+=-26*exp(-((x-140)/42)**2-((z+52)/32)**2)+6*exp(-((x-117)/16)**2-((z+89)/23)**2)
 return v
body(profile,'face',52,vs=[(r[0]+192)/383 for r in profile],extra=cheeks)
ball((0,-198,-31),(52,46,36),'nose',18,10)
ball((-9,-240,-22),(19,4,7),'tan',9,4)
for d in (-1,1):
 ball((d*29,-226,-50),(10,5,6),'line',8,4)
 ball((d*214,-16,-40),(33,24,47),'tan',12,7)
 ball((d*222,-34,-39),(17,11,29),'coral',9,5)
group='Whiskers'
ball((0,46,-3),(215,169,169),'copper',24,12)
for d in [-1,1]:
 for i in range(3):
  tube([(d*(164+i*5),-66+i*66,81),(d*(199+i*7),-68+i*66,32),(d*(211+i*8),-77+i*68,-10),(d*(214+i*8),-77+i*70,-41),(d*(200+i*9),-70+i*72,-81)],[20,37,31,24,0],'copper',9,Y)
 for j in range(3):
  x=192-j*19;y=-90-17*j;z=-85-23*j
  tube([(x*d,y,z+26),((x+5)*d,y,z),((x-3)*d,y+3,z-24),((x-29)*d,y+7,z-48)],[13,27,23,0],'copper',9,Y)
for i in range(-4,5):
 a=i*.31
 p=V((148*sin(a),-30-133*cos(a),-159+43*(1-cos(a))))
 tube([p+Z*13,p-Y*2-Z*9,p+Y*7-Z*30,p+Y*17+X*i*4-Z*(58-abs(i)*4)],[17,33,30,0],'copper',10,Y)
group='Expression'
for d,side in [(-1,'.R'),(1,'.L')]:
 C=V((d*82,-174,11));Q=R('Z',d*20)
 def at(x,y,z):return C+Q@V((d*x*.88,y,z*.91))
 bn='eye'+side;bind[bn]=(C+offset,C+offset+Z*32,'head')
 if d<0:
  tube([at(-54,-8,-8),at(-32,-12,4),at(-3,-16,9),at(28,-12,5),at(49,-4,-5),at(59,0,-12)],[1,6,8,8,5,0],'lash',8,Y)
 else:
  ball(at(-4,-1,0),(52,35,50),'lash',16,9,Q)
  ball(at(-5,-14,-5),(47.52,36,46.41),'white',18,10,Q)
  # inlaid iris curved over cornea
  eyes=[]
  for h in [0,.4,.72,1]:
   rr=[]
   for j in range(20):
    a=d*j*tau/20;x=-9+34*h*cos(a);z=3+37*h*sin(a)
    rr.append((vert(at(x-5,-15.7-36*sqrt(max(0,1-(x/54)**2-(z/51)**2)),z-5)),(.5+d*h*.5*cos(a),.5+h*.5*sin(a))))
    if not h:break
   eyes.append(rr)
  for l in range(3):
   for j in range(20):
    row={eyes[u][w%len(eyes[u])][0]:eyes[u][w%len(eyes[u])][1] for u,w in [(l,j-1),(l+1,j-1),(l+1,j),(l,j)]}
    face(list(row),'iris',list(row.values()))
 bn='brow'+side;bind[bn]=(C+offset+Z*57,C+offset+Z*91,'head')
 h=12*d
 C+=Q@Y*(13 if d>0 else 5)
 tube([at(-58,-4,52+h),at(-43,-14,60+h),at(-14,-16,67+h),at(23,-14,73+h),at(51,-4,66+h),at(74,7,51+h)],[(3,4),(16,16),(18,20),(16,19),(13,13),(0,0)],'brow',10,Y)
 tube([at(-43,-25,64+h),at(-10,-32,75+h),at(28,-28,80+h),at(48,-15,72+h)],[0,5,4,0],'fire',6,Y)
