exec(part('structures','def sidept','for i in range(6,len(main)'))
ran.seed(224)
def tower(path,keys,u,v,turn):
 with data.libraries.load(os.path.abspath('../'+path+'.blend')) as (a,b):b.objects=[n for n in a.objects if n.startswith(keys)]
 for o in b.objects:
  actor.objects.link(o);o.hide_viewport=False
  if not o.parent:o.location=here(u,v,.11);o.rotation_euler.z=turn
  if o.name.startswith('03 • Riptide'):o.rotation_euler.x=radians(23)
  o.name='defense • '+o.name
def spot(n):
 _,a,v,h,turn,i=sites[n-1];return a,v,turn
if 'defense' in views:
 a,v,_=spot(12);tower('water-cannon/water-cannon',('01 •','02 •','03 •'),a,v,JET:=5.11)
 a,v,_=spot(13);tower('lightning-tower/lightning-tower',('LW_',),a,v,5.2)
 for n,turn in ((5,.92),(20,-.35)):a,v,_=spot(n);tower('freezer/freezer',('Core_','Bill_','Cap_', 'B1_', 'B2_'),a,v,turn)
def finished(kind,p,q,n,target):
 """A tier 6 tower on square n, with its head turned to a point on the road."""
 from upgraded import load
 a,v,turn=spot(n);objs,yaw=load(kind,p,q,actor)
 for o in objs:
  if not o.parent:o.location=here(a,v,.16);o.rotation_euler.z=turn
 yaw.rotation_euler.z=atan2(target[1]-v,target[0]-a)+pi/2-turn
 for o in objs:o.name=('off • ' if o.hide_render else 'build-group • ')+o.name
if 'build-group' in views:
 finished('cannon',6,2,26,(-68,116));finished('lightning',6,2,25,(-72,136))
exec(open('source/crowd.py',encoding='utf8').read().split('kids=')[0])
kids=poses('surfer',[1,5,10,15,19]);boss=poses('tower-breaker',[1,9,16])
s.frame_set(1)
shot='defense'
def surfer(a,v,big,ang,z0=None):
 scale=rand(.94,1.07)
 for me in pick(boss if big else kids):
  o=obj(shot+(' • Breaker' if big else ' • Rider'),me,actor,here(a,v,.012) if z0 is None else (a,v,z0),ang,scale)
  if z0 is not None:o.rotation_euler.x=rand(-1.12,1.3);o.rotation_euler.y=rand(-.61,.61)
def crowd(q,first,last,avoid):
 for j in range(first,last,5):
  for k in range(5):
   if ran.random()<.21:continue
   off=(k-2)*2.27+rand(-.28,.28)
   p,t=sidept(q,len(q)-j-1,1,off)
   a,v=p.xy
   if hypot(a-avoid[0],v-avoid[1])<4.3:continue
   surfer(a+rand(-.48,.48),v+rand(-.42,.42),ran.random()<.11,t+pi/2+rand(-.41,.41))
if 'build-group' in views:
 shot='build-group';crowd(lines[2],210,440,(0,0));shot='defense'
if 'defense' in views:
 for i,q in enumerate(lines):crowd(q,2,(300,170,52,52)[i],(58.6,64))
exec(part('make','@lru_cache','def shader'))
exec(part('make','def mesh','def blend'))
spray=data.materials['Ice • backlit'];light=data.materials['Signal']
if 'defense' in views:
 b=Batch()
 a,v,_=spot(12);muzzle=here(a,v,12.13);f=polar(-pi/2+JET);u=Z.cross(f)
 def jetpos(t):
  l=4.95+14.8*t
  return muzzle+f*l-Z*(l*tan(radians(23))+4.28*t*t)
 def ripple(t,i):
  a=t*4.3+tau*i/18
  return jetpos(t)+(u*cos(a)+Z*sin(a))*(.76+.16*cos(t*tau)+.22*t**3)
 for i in range(18):
  b.rows([[ripple(t,j) for j in [i,i+1]] for t in np.linspace(0,1,38)],pick(['a9ffff','03b1ff','01ddec','0bcffb','008aff']))
 for j in range(120):
  t=rand(0,1);p=ripple(t,j)+polar(rand(0,tau))*rand(.1,1.1)
  b.pole(p,p+f*rand(.18,1.11)-Z*.3,rand(.029,.11),'dfffff',.012,6)
 hit=jetpos(1);hit.z=height(*hit.xy)+.1
 for j in range(56):
  d=polar(rand(0,tau));l=rand(.78,5.1);h0=rand(.68,4.71)
  def arcp(t):return hit+d*l*t+Z*h0*(1.78*t-t*t*1.4)
  for k in range(8):b.pole(arcp(k/8),arcp((k+1)/8),.22-k*.024,pick(['4beeff','ecffff','33d6ff']),.197-k*.024,6)
 for j in range(7):
  p=hit+polar(j*2.4)*rand(1.6,5);surfer(p.x,p.y,j==2,rand(-1,1),hit.z+rand(2.4,5.86))
 b.save('defense • High pressure',spray,actor)
 b=Batch()
 for j in range(3):
  a,v,_=spot(13);p=here(a,v,14);q=here(53-j*2,27+j*5.5,1.5)
  for k in range(12):
   m0=p.lerp(q,1/(12-k))+(polar(rand(0,tau))*rand(.38,1.62) if k<11 else V())
   b.pole(p,m0,.26,'7062ff',.083,6);b.pole(p+V((.12,-.09,.07)),m0+V((.12,-.09,.07)),.168,'d2faff',.04,6);p=m0
 b.save('defense • Arc',light,actor)
