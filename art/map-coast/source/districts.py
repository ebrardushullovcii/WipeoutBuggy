ran.seed(913)
# Keep the jumping and through lanes free of solid and overhanging props.
def protected(a,v,r=0):
 if at(pad,a,v)<6+r or at(apron,a,v)<4+r or at(D,a,v)<8+r:return True
 for _,u,w,dx,dy,l,_ in stunts:
  if -42<(a-u)*dx+(v-w)*dy<l+30 and abs((v-w)*dx-(a-u)*dy)<6+r:return True
 return False
for o in list(green.objects)+list(low.objects)+list(cliff.objects)+list(mark.objects)+list(hardware.objects):
 a,v,h=o.location
 if o.name.startswith(('Sea oats','Shingle','Heliconia','Wax','Island poppies','Ochre','Pincher')):
  if at(pad,a,v)<.3 or at(apron,a,v)<0 or (at(D,a,v)<5.8 and not o.name.startswith('Shingle')):data.objects.remove(o,do_unlink=True)
 elif o.name.startswith(('Coconut','Drum','Bend','Course stake','Sail','Tuff','Parasol')) and -93<a<96 and -78<v<98 and not (abs(a)<18 and v<26):
  if protected(a,v,1 if o.name.startswith('Coconut') else 0) and not clearLine(a,v,.1):data.objects.remove(o,do_unlink=True)
# Reef sparkle runs along the waterline, broken up where the sand shelves.
b=Batch()
for j,i in zip(*np.where((H<.13)&(H>-.07)&(outer<263))):
 if ran.random()<.19:continue
 u,v=x[j,i],y[j,i]
 for k in range(3):
  r=rand(.08,.32);b.ball((u+rand(-.54,.54),v+rand(-.54,.54),.048),(r*1.54,r,.29*r),pick(['e3ffff','aaffff','eeffff']),5,2)
for j in range(5700):
 a=rand(-330,330);v=rand(-162,370)
 if height(a,v)>.05:continue
 length=rand(.56,7.4);width=rand(.032,.191)
 b.rows([[(a+length*t,v+.12*sin(6*t+j)+u*width*sin(pi*t),.059+.013*cos(5*t+j)) for u in [-1,1]] for t in np.linspace(0,1,6)],pick(['aeffff','80f3fd','ffffff','5cf8f8']))
b.save('Atoll • whitecaps',spray,sea)
# Colour-coded streamers and low breakaway verge posts.
colors=['ff4727','00bbdf','ffae00','a460ff']
for k,q in enumerate(lines):
 b=Batch()
 for z0,z1,c0 in [(-.45,4.86,navy),(.84,1.08,milk),(1.14,1.37,colors[k]),(4.62,4.91,butter)]:
  b.pole(Z*z0,Z*z1,.097 if z0<0 else .11,c0)
 for j,col0 in enumerate([milk,colors[k],colors[k],colors[k],milk,colors[k],navy]):
  b.rows([[V((u*1.3,.19*sin(4*u),z0-.4*u)) for u in np.linspace(0,1,9)] for z0 in (1.94+j*.38,2.32+j*.38)],col0)
 b.ball(Z*4.97,.15,butter)
 b.save('Port flag %d'%(k+1),paint)
 for j in range(8,len(q)-24,25):
  for sign in [-1,1]:
   p,t=sidept(q,j,sign,7.23)
   if at(pad,p.x,p.y)<2 or clearLine(p.x,p.y,0) or at(apron,p.x,p.y)<2 or at(D,p.x,p.y)<6.55 or (abs(p.x)<23 and abs(p.y+22)<11):continue
   sail=(j-8)%100==0 or j==33
   put('Port flag %d'%(k+1) if sail else 'Course stake',mark,p,t+sign*pi*.5,1.23 if j==8 else 1)
# Landmark sails above the northern pasture. Bright citrus under low orchard canopies.
b=Batch()
for z0,z1,r0,r1,c0 in [(-1,1,3.1,3.1,navy),(1,10,2.9,1.91,milk),(10,10.7,2.34,2.34,aqua),(10.7,13.4,2.44,.13,coral)]:
 b.pole(Z*z0,Z*z1,r0,c0,r1,24)
for j in range(4):
 a=j*pi*.5+.51;u=V((cos(a),0,sin(a)));v=V((-sin(a),0,cos(a)));p=V((0,-2.85,10.1))
 b.pole(p,p+u*7,.161,navy,.092)
 for k in range(9):
  m0=p+u*(1.6+.55*k)
  b.add([m0,m0+.55*u,m0+.55*u+v*1.24,m0+v*1.24],[(0,1,2,3)],coral if k in (0,7) else butter if k==8 else milk)
 b.pole(p+u*1.6+v*1.24,p+u*6.56+v*1.24,.061,hemp)
disc(b,(0,-2.6,10.1),.57,1.2,aqua);disc(b,(0,-3.23,10.1),.34,.25,butter)
b.save('Wind pump',paint)
for a,v,r in [(-11,237,1.4),(39,213,.91),(58,278,1.09)]:put('Wind pump',hardware,here(a,v),-.34,r)
b=Batch()
b.pole(-Z*.37,Z*4,.45,'85462a',.21)
for j in range(8):
 p=polar(j*2.4)*rand(.8,1.98)+Z*rand(3.75,6)
 b.pole(Z*2,p,.17,'754026',.09);b.ball(p,(2.03,1.88,1.71),pick(['619c1e','3ca533','87c323','21894a']),10,6)
 for k in range(6):b.ball(p+polar(k*2.4)*1.88-Z*.55,.27,pick([butter,'ff681e']),8,4)
b.save('Calamansi',leaf)
for a,v in [(-162,110),(-91,191),(-123,123),(-53,156)]:
 for j in range(9):
  u,w=a+j%3*10+rand(-1,1),v+j//3*9+rand(-1,1)
  if not protected(u,w,3):put('Calamansi',green,here(u,w),rand(-pi,pi),rand(.8,1.25))
for a,v,h0 in [(206,51,.65),(169,38,.48)]:
 if not protected(a,v,2):put('Sunbreak Light',hardware,here(a,v),0,h0)
def fieldfree(u,w,r):
 return height(u,w)>.46 and not protected(u,w,r) and at(grad,u,w)<.52 and free(u,w,r)
for j in range(245):
 a,v=rand(-234,229),rand(-72,288)
 if abs(a)<82 and v<72 or not fieldfree(a,v,1):continue
 for k in range(19):
  u,w=a+rand(-6,6),v+rand(-5,5)
  if not fieldfree(u,w,1.52 if k<3 else .61):continue
  if k<3:palm(u,w,rand(.77,1.63),rand(-pi,pi))
  elif k==6:
   r=rand(.65,2.32);rockAt(here(u,w,-.29*r),(1.12*r,r,.86*r))
  else:put('Wax myrtle %d'%(k%4) if k%4==1 else 'Heliconia %d'%(k%6),low,here(u,w,-.14),rand(-pi,pi),rand(.69,1.59))
# Mixed ground cover groups use linked meshes. Keep pebbles low in the tire paths.
for k in range(14):
 b=Batch()
 for j in range(28):
  t=rand(0,tau);p=polar(t)*rand(.1,1.59)-Z*.142;d=polar(t+1.22);l=rand(.19,.72)
  b.add([p-d*.085,p+d*.085,p+Z*l+polar(t)*l*.61],[(0,1,2)],['44821d','669e12',pick(['c7da36','ffde5a','b3dd27','94c426'])])
  if j<4 and k%2==1:
   m0=p+Z*l
   for f0 in range(5):
    e=polar(f0*tau/5);u=polar(f0*tau/5+1.58)
    b.add([m0,m0+e*.105+u*.061,m0+e*.166+Z*.093,m0+e*.105-u*.061],[(0,1,2,3)],[milk,butter,coral,'ff78a1'][k%4])
 b.save('Dune carpet %02d'%k,leaf)
for j in range(5300):
 a,v=rand(-227,231),rand(-81,288)
 if j<1450:
  q=pick(lines);p,t=sidept(q,ran.randrange(2,len(q)-2),pick([-1,1]),rand(6.3,12));a,v=p.xy
 if abs(a)<79 and v<55 or height(a,v)<.27:continue
 for k in range(4):
  u,w=a+rand(-4,4),v+rand(-2,2)
  if height(u,w)<.11 or at(grad,u,w)>.62 or at(pad,u,w)<1:continue
  if at(D,u,w)<5.75 or height(u,w)<2.4 or at(apron,u,w)<.7:
   if ran.random()<.37:put('Shingle %02d'%ran.randrange(5),low,here(u,w,-.04),rand(0,tau),rand(.33,.89))
  else:
   o=put('Dune carpet %02d'%ran.randrange(14),low,here(u,w,-.02),0,rand(.74,1.41))
   o.rotation_euler=V((height(u-.5,w)-height(u+.5,w),height(u,w-.5)-height(u,w+.5),1)).to_track_quat('Z','Y').to_euler()
   o.rotation_euler.rotate_axis('Z',rand(0,tau))
# Framing the high-risk takeoffs. A wind-bent palm and an exposed cluster on each key.
for label,a,v,dx,dy,l,h0 in stunts[:2]:
 for side in [-1,1]:
  u=a+side*7.7;w=v+dy*(l+3*side)
  palm(u,w,.84 if side==1 else 1.16,0 if side>0 else pi)
  for j in range(18):
   u0=u+rand(-1.45,1.45);w0=w+rand(-2.8,2.8)
   if j%6==0:rockAt(here(u0,w0,-1.2),(1.25,1.14,1.82))
   else:put('Heliconia %d'%(j%6),low,here(u0,w0,-.21),rand(0,tau),rand(.83,1.46))
  for j in range(48):
   u0=a+side*rand(4.1,8.04);w0=v-dy*rand(-1,18)
   put('Island poppies %d'%(j%6),low,here(u0,w0,-.14),rand(0,tau),rand(.6,1.51))
  for j in range(3):put('Channel float %d'%(j%2),sea,(a+side*(6.7+j*.72),v+dy*(8+j*3.8),0),0,.92)
