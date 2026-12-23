def textplate(b,word,center,w,h,color,depth=.06):
 # Convert the bundled Bfont to local geometry.
 ca=data.curves.new(word,'FONT');ca.body=word;ca.align_x='CENTER';ca.align_y='CENTER'
 ca.extrude=.035;ca.bevel_depth=.012;ca.bevel_resolution=2;ca.resolution_u=6
 o=obj(word,ca,hardware);dg=bpy.context.evaluated_depsgraph_get();me=o.evaluated_get(dg).to_mesh()
 co=np.array([v.co[:] for v in me.vertices]);lo=co.min(axis=0);hi=co.max(axis=0)
 co=(co-(lo+hi)/2)/(hi-lo)
 b.add([V(center)+V((a*w,-c*depth,v*h)) for a,v,c in co],[tuple(f.vertices) for f in me.polygons],color)
 o.evaluated_get(dg).to_mesh_clear();data.objects.remove(o,do_unlink=True);data.curves.remove(ca)
# Enamel festival gantries. All kit pieces face -Y, Z up.
def cylinder(b,x,y,z0,z1,r,c,r1=None,n=20):b.pole((x,y,z0),(x,y,z1),r,c,r1,n)
def arm(b,p,q,w,h,c):
 v=V(q)-V(p);b.box((V(p)+V(q))/2,(w,h,v.length),c,v.to_track_quat('Z','Y').to_matrix(),.06)
def disc(b,p,r,d,c,n=32):b.pole(V(p)+Y*d/2,V(p)-Y*d/2,r,c,n=n)
def checker(b,p,w,h,n=10):
 for j in range(2):
  for k in range(n):b.box(V(p)+X*w*((k+.5)/n-.5)+Z*(j-.5)*h/2,(w/n,.066,h/2),milk if (k+j)%2 else navy,bev=.003)
def mascot(b,p,r):
 # Sunbreak's duck in blue racing goggles
 p=V(p)
 def bulb(x,y,z,a,d,h,c):b.ball(p+V((x,y,z))*r,(a*r,d*r,h*r),c,20,13)
 bulb(0,0,0,1,.89,.94,'ffcd0e')
 bulb(0,-.84,-.32,.65,.52,.17,'fb5a0b')
 bulb(0,-.86,-.19,.76,.54,.136,'ff8410')
 for j in [-1,1]:
  x=.411*j
  for y,rad,c in [(-.76,.44,navy),(-.84,.38,milk),(-.92,.337,aqua),(-.96,.29,'163347')]:disc(b,p+V((x,y,.18))*r,rad*r,.102*r,c)
  bulb(x-.076,-1.02,.28,.089,.032,.091,'ffffff')
  bulb(x+.093,-1.023,.136,.042,.023,.04,mint)
  bulb(j*.934,0,.127,.095,.45,.17,navy)
 for j in range(3):bulb((j-1)*.19,0,.89,.13,.16,.31-j*.049,butter)
# Race portal, authored in the same kit language as the receiving gantry.
b=Batch()
for j in [-1,1]:
 u=j*9.25
 for z0,z1,r0,color in [(-1,.7,1,navy),(.7,2.5,.74,coral),(2.5,7.4,.56,aqua),(7.4,11,.21,navy)]:
  cylinder(b,u,0,z0,z1,r0,color)
 for z0 in [1.3,1.68,2.49,3.15,5.88,7,7.6]:cylinder(b,u,0,z0,z0+.21,.77,milk if z0!=7 else butter)
 for k in [-1,1]:arm(b,(u,2.4*k,.2),(u,0,5.6),.38,.43,navy)
 b.add([(u,0,10.93),(u+j*3,.1,10.33),(u,0,9.34)],[(0,1,2)],coral)
 b.ball((u,0,11),.24,butter)
 for z0 in (6.1,7.99):arm(b,(u,0,z0),(0,0,z0+.47),.33,.47,navy)
 checker(b,(j*7.41,-.31,7.09),3.83,1.88,6)
 for i in range(6):disc(b,(j*(5.86+.56*i),-.41,5.96),.129,.09,butter)
 bunting(b,(u,0,9.66),(j*1.03,0,10.28),.93,12)
 ring(b,(j*5.5,-.67,7.14),.89,.245,[coral,milk])
for w,y0,h0,col0 in [(10.86,0,3.55,navy),(10.53,-.23,3.23,butter),(10.24,-.44,2.91,coral)]:b.box((0,y0,7.74),(w,.46,h0),col0,bev=.2)
textplate(b,'SALT RUSH',(.06,-.7,7.59),8.68,1.68,navy,.12)
textplate(b,'SALT RUSH',(0,-.81,7.72),8.68,1.68,milk,.13)
mascot(b,(0,0,10.94),1.91)
b.save('Salt Rush • arch',paint)
gate=(198,146,3.03)
put('Salt Rush • arch',hardware,gate,-pi/2)
b=Batch()
for z0 in (1,2.94):
 b.box((0,0,z0),(17.6,.54,.85),navy,bev=.1)
 for i in range(20):
  a=-8.5+i*.84
  b.add([(a+x0,-.276,z0+z) for x0,z in [(0,-.33),(.82,-.33),(1.18,.33),(.36,.33)]],[(0,1,2,3)],coral if i%2 else milk)
for j in [-1,1]:
 arm(b,(j*1,0,3),(j*8,0,1),.3,.36,iron)
 for u in (3.4,6.7):
  b.box((j*u,0,3.57),(.72,.67,.39),navy)
  b.ball((j*u,0,3.92),(.28,.28,.36),'ff2610')
for yy,r,col0 in [(-.4,2.59,navy),(-.54,2.44,milk),(-.71,2.26,'db2a24')]:disc(b,(0,yy,2.89),r,.22,col0,48)
ring(b,(0,-.92,3.49),.83,.2,milk)
b.box((0,-1.04,2.44),(2.48,.43,1.85),navy,bev=.16)
b.box((0,-1.2,2.51),(2.34,.42,1.74),butter,bev=.14)
disc(b,(0,-1.45,2.68),.306,.13,navy)
b.box((0,-1.48,2.33),(.29,.11,.64),navy)
b.save('LOCK • rising barrier',paint)
lock=put('LOCK • rising barrier',hardware,gate,-pi/2);lock['open_local_z_m']=6.2
b=Batch()
for k in range(94):
 u=192+.58*k
 b.box((u,146,2.82),(.571,18.55,.4),pick(timbers),bev=.03)
 for j in [-1,1]:
  b.box((u,146+8.33*j,3.04),(.559,.74,.045),milk if (k//3)%2 else coral)
  if k%6==0:
   b.pole((u,146+9*j,-.5),(u,146+9*j,4.41),.32,navy)
   ring(b,(u,146+9*j,4.02),.34,.088,hemp,X,Y,12)
   if k<=84:rope(b,(u,146+9*j,4.15),(u+3.48,146+9*j,4.15),.4,.093)
for k in range(3):
 for i in range(26):b.box((193.5+k*.61,146+(i-12.5)*.61,3.043),(.61,.61,.036),navy if (i+k)%2 else milk)
b.save('Salt Rush • departure pier',wood,hardware)
for j in [-1,1]:
 for k in range(4):
  put('Sail %d'%(k%3),mark,here(190-4*k,146+j*8,-.2),j*pi/2,1.31)
  put('Sail %d'%(k%3),mark,(209+6*k,146+j*8.5,3),j*pi/2,1.51)
# Preview the receiving grid across the water, past the level transition.
b=Batch()
for j in [-1,1]:
 u=j*8.3
 cylinder(b,u,0,-1,8.6,.38,aqua)
 for h0 in (1,1.6,5.6,7.3):cylinder(b,u,0,h0,h0+.27,.47,coral)
 checker(b,(j*6.2,0,6.74),4.26,1.5,6)
 bunting(b,(u,0,8.42),(0,0,9.3),.62,13)
b.box((0,0,6.89),(8.64,.48,2.61),navy,bev=.14)
b.box((0,-.29,6.89),(8.23,.36,2.29),coral,bev=.11)
textplate(b,'START',(0,-.57,6.89),6.98,1.69,milk,.15)
mascot(b,(0,0,9.39),1.46)
b.save('Derby • far grid',paint)
put('Derby • far grid',hardware,(240,146,3.03),-pi/2)
for j in [-1,1]:
 for i in range(2):
  a=222+i*13;v=146+j*13
  b=Batch()
  for du in [-4,4]:
   for dv in [-4,4]:b.pole((du,dv,-4),(du,dv,0),.29,navy)
  for k in range(20):b.box((k*.5-4.75,0,-.22),(.48,10.5,.44),pick(timbers))
  if i==0 and j==-1:b.save('Piles • fish market',wood)
  put('Piles • fish market',hardware,(a,v,3))
  put('Boathouse %d'%((i+j)%3),hardware,(a,v,3),0 if j==1 else pi,1.14)
