# Race dressing in 08. Keep every piece here pass-through even on the sand wings.
ran.seed(430)
def loose_model(name,b):
 o=b.save(name,paint,mark)
 me=o.data
 data.objects.remove(o,do_unlink=True)
 return me
b=Batch()
b.box((0,0,.07),(.89,.89,.14),navy,bev=.055)
for i,c in enumerate([coral,milk,coral,milk,coral]):
 cylinder(b,0,0,.14+.19*i,.14+.19*(i+1),.355-i*.058,c,.355-(i+1)*.058,12)
cone=loose_model('FLY_Cone',b)
b=Batch()
for j in range(3):
 ring(b,(0,0,.176+j*.335),.475,.177,[navy,coral,navy][j],X,Y,18)
tyres=loose_model('FLY_Tires',b)
def toss(me,p):
 o=obj(me.name,me,mark,p,rand(-.3,.3))
 o['on_hit']='toss';o['blocking']=False
# Arches with inflated striped elbows. Hang the low point of the rope above 7 m.
for d in [48,143,312,352,502,617,751,902,979,1154,1304,1450,1619,1771,1874]:
 w=float(racing(d))+1.8
 b=Batch()
 for j in [-1,1]:
  p=beside(d,j*w,-.7);q=at(d,j*w,9.2)
  b.pole(p,q,.141,navy,n=9)
  b.ball(q,(.24,.24,.24),butter,9,6)
  if d in (48,312,502,902,1154,1450,1771):
   for k in range(5):
    b.pole(p.lerp(q,k/6),p.lerp(q,(k+1)/6),.62,[aqua,navy,coral,milk,coral][k],n=12)
   prev=p.lerp(q,5/6)
   for k in range(12):
    t=(k+1)*pi/24
    dest=at(d,j*w*cos(t),7.55+2.45*sin(t))
    c=(aqua if d<950 else coral) if k<5 else (milk if k%2 else navy)
    b.pole(prev,dest,.61,c,n=12);b.ball(dest,(.61,)*3,c,10,6)
    prev=dest
   ring(b,at(d,j*w,3.7),.66,.18,butter,X,Y,12)
 bunting(b,at(d,-w,8.8),at(d,w,8.8),1.16,23)
 b.save('PASS_Festival arch',paint,mark)
for d,j in [(34,1),(127,1),(202,-1),(348,-1),(489,1),(631,-1),(678,1),(846,-1),(961,1),(1161,-1),(1292,1),(1502,-1),(1614,1),(1754,-1),(1882,1)]:
 for k in range(5):
  a=d+k*2.07
  p=beside(a,j*(racing(a)+2.7+rand(-.25,.32)))
  for me in kids[k%3]:
   obj('PASS_Fan',me,mark,p,yaw(a)+j*pi/2+rand(-.4,.4),1.)
 for k in range(3):
  a=d+k*3.9
  toss(tyres,beside(a,j*(racing(a)+.9)))
 for k in [0,1]:
  a=d-4-k*5
  tag='Palm' if d<930 else 'Saguaro'
  o=plant(tag,(k+d)%3,mark,beside(a,j*(racing(a)+3.6),-.26),rand(0,tau),rand(.87,1.14))
  o.name='PASS_'+tag;o['blocking']=False
# Low posts every 9 m on both sides, straight through at any speed. Nothing makes a road feel faster.
b=Batch()
for z0,z1,r0,c in [(-.5,.3,.12,navy),(.3,.62,.13,milk),(.62,.94,.13,coral),(.94,1.2,.13,milk),(1.2,1.34,.15,butter)]:cylinder(b,0,0,z0,z1,r0,c,n=8)
post=loose_model('PASS_Post',b)
for k,a in enumerate(np.arange(-24,L+16,9.)):
 for j in [-1,1]:
  if any(p-6<a<q+6 for p,q in cuts) and j==-1 and (min(abs(a-p) for p in cuts[0]+cuts[1])<26):continue
  if any(p-1<a<p+gap+2 for p,g,m,h,gap in jumps):continue
  p0=at(a,j*(racing(a)+.75));skip=False
  for i,(a0,a1) in enumerate(cuts):                     # none on the shortcuts
   x0,y0,t0=line(a0);l=(p0.x-x0)*cos(t0)+(p0.y-y0)*sin(t0);u=(p0.x-x0)*sin(t0)-(p0.y-y0)*cos(t0);skip|=-8<l<cutlen(i)+8 and abs(u)<float(shortcut_width(i,min(max(l,0),cutlen(i))))+2
  if skip:continue
  o=obj('PASS_Post',post,mark,p0,yaw(a));o['blocking']=False
for d in [71,157,299,353,470,560,635,791,977,1133,1180,1425,1534,1625,1780,1894]:
 for j in [-1,1]:
  for k in range(3):
   a=d+k*3.5
   toss(cone,beside(a,j*(racing(a)+.46)))
