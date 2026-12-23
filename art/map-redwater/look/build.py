"""Dress Redwater: new ground, rock, town, harbour and plants on top of the layout.

  blender -b map-redwater.blend -P look/build.py          writes look.blend; the layout file stays as it is

Works by name. The ground material, the houses, the humps and the horizon replace the plain ones on the whole map.
Only the corner east of the town (the harbour) is dressed with everything. Its places are the lists below."""
import bpy,sys,os,json,re,time,random,numpy as np
sys.path[:0]=['look'];import ground,rocks,town,harbour,flora,more
from brush import *
t0=time.time();s=bpy.context.scene;s.name='Redwater • harbour look';db=bpy.data;plan=json.load(open('work/map.json'));z=np.load('work/map.npz');X0,X1,Y0,Y1=plan['extent']
COL={c.name[:2]:c for c in s.collection.children}
Zg,C,A=ground.finish(z['z'],z['rgb'],z['sandy'],plan);g=s.objects['Redwater • ground'];ground.apply(g,Zg,C,A,ground.material())
def ht(x,y):
 u,v=min(max(x-X0,0),X1-X0-.01),min(max(y-Y0,0),Y1-Y0-.01);i,j=int(u),int(v);a,b=u-i,v-j;return float((1-a)*((1-b)*Zg[j,i]+b*Zg[j+1,i])+a*((1-b)*Zg[j,i+1]+b*Zg[j+1,i+1]))
def normal(x,y,e=1.):return V((ht(x-e,y)-ht(x+e,y),ht(x,y-e)-ht(x,y+e),2*e)).normalized()
clay=painted('Redwater clay',.55,.8,0,.03);paint=painted('Redwater enamel',.98,.42,0,.014);wood=painted('Redwater cedar',1.5,.66,0,.024);stone=painted('Redwater stone',.43,.82,0,.05)
brass=painted('Redwater brass',.7,.27,0,.01);wet=painted('Redwater drop',0,.06,.45);leaves=painted('Redwater leaves',0,.56,.12);cloud=painted('Redwater clouds',0,.9,.42)
brass.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.35
for m in db.meshes:                                                    # free the names for the finished pieces
 if m.name.startswith(('Mining house','Roof ','Rock arch','Mine roof','Tailings','Berth')):m.name='layout '+m.name
kit={};kit.update(rocks.make(stone));kit.update(town.make(clay,paint,wood));kit.update(harbour.make(paint,wood,brass,wet));kit.update(more.make(stone,paint,wood,clay));green,hulls=flora.make(leaves)
kit['Tumbleweed roll']=None;del kit['Tumbleweed roll']
# ---- Whole map: same names, new shapes
old={o.name for o in s.objects}
for o in list(s.objects):
 if o.type!='MESH':continue
 n=o.data.name.split('.')[0].removeprefix('layout ')
 if n.startswith('Mining house'):low=o.location.z<10.1;o.data=kit[re.match(r'Mining house \d',n)[0]+('' if low else ' tall')]
 elif n in('Roof wedge','Roof bridge','Rock arch 46','Rock arch 42','Mine roof','Tailings cone'):o.data=kit[n]
 elif n=='Berth inset' or n.startswith(('Cache','Wayfinder')):db.objects.remove(o)   # the game brings chests and squares of its own
 elif n=='Berth':linked=min(plan['sites'],key=lambda q:hypot(q[1]-o.location.x,q[2]-o.location.y))[4];o.data=kit['Berth linked' if linked else 'Berth'];o.location.z-=.086
 elif n=='Foundation':g_=min(plan['groups'],key=lambda q:hypot(q['x']-o.location.x,q['y']-o.location.y));o.data=more.quay(g_['corners']).save('Foundation '+g_['name'],paint)
 elif n.startswith('Flag • lip'):o.data=kit['Harbour flag'];o.location.z-=1.7
 elif n.startswith('Rim'):db.objects.remove(o)
 elif o is not g:
  for i in range(len(o.data.materials)):o.data.materials[i]=paint
def put(n,x,y,z=None,turn=0.,size=1.,c='06',solid=0,lean=0.,roll=0.,pitch=0.,sink=0.):
 """Stands on the ground, unless z is given. lean 0..1: how much it follows the slope. Angles in degrees."""
 me=kit[n] if n in kit else green[n];o=db.objects.new(n,me);COL[c].objects.link(o);up=V((0,0,1)).lerp(normal(x,y),lean).normalized();o.location=(x,y,(ht(x,y) if z is None else z)-sink)
 o.rotation_euler=(V((0,0,1)).rotation_difference(up).to_matrix().to_4x4()@rot('Z',turn)@rot('X',roll)@rot('Y',pitch)).to_euler();o.scale=(size,)*3
 if c in('03','04','06','07'):o['solid']=int(solid)
 return o
r=Random(12)
for j in range(27):                                                    # the horizon
 a=j*tau/27+r.uniform(-.05,.05);put('Red butte %d'%(j*2%3),cos(a)*(485+r.uniform(-25,70)),12+sin(a)*(415+r.uniform(-20,60)),-8,r.uniform(0,360),r.uniform(.72,1.25),'09')
def far_dunes():
 """Desert around the map, so nobody sees below the buttes from high up. Shares every point with the edge of the ground, runs into the haze. Only to look at.
 Its sand has no blotches: those darken the paint by a third, and then the map lies in the desert like a bright carpet."""
 ease=lambda a,c,x:(lambda t:t*t*(3-2*t))(min(max((x-a)/(c-a),0),1))
 b=Batch(77);e=[]
 for (x0,y0),(x1,y1) in (((X0,Y0),(X1,Y0)),((X1,Y0),(X1,Y1)),((X1,Y1),(X0,Y1)),((X0,Y1),(X0,Y0))):
  n=int(max(abs(x1-x0),abs(y1-y0)));assert n%8==0;e+=[(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n) for i in range(n)]
 q=e[::8];n,m=len(q),len(e);out=[7,16,28,44,64,90,122,160,210,280,380,540,800,1250];P=[(x,y,ht(x,y)) for x,y in e];mx,my=(X0+X1)/2,(Y0+Y1)/2
 def wave(x,y):w=x*.8+y*.35+18*sin(y*.021);return 5.5*(1-abs(sin(w*.034+.7*sin(y*.013))))**1.3+2.2*sin(x*.047+y*.031)                # long backs with a crest, like the dune sea
 for d in out:
  for x,y in q:
   l=hypot(x-mx,y-my);u,v=x+(x-mx)/l*d,y+(y-my)/l*d;t=ease(0,75,d);low=-4-9*ease(250,1250,d);P.append((u,v,(ht(x,y)-.4)*(1-t)+(low+wave(u,v))*t))
 F=[[m+j*n+i,m+(j+1)*n+i,m+(j+1)*n+(i+1)%n,m+j*n+(i+1)%n] for j in range(len(out)-1) for i in range(n)]
 for i in range(n):F+=[[8*i+4,m+i,m+(i+1)%n]]+[[8*i+k,m+(i+(k>3))%n,(8*i+k+1)%m] for k in range(8)]      # from every metre to every eighth
 def tint(p):
  d=max(abs(p.x-mx)-(X1-X0)/2,abs(p.y-my)-(Y1-Y0)/2,0);h=min(max((p.z+6)/9,0),1);return mix(mix('f3bd78','ffd896',h),'e3a582',.75*ease(60,900,d))
 b.add(P,F,tint,True,None,.0);return b.save('Far dunes',painted('Redwater far sand',0,.86))
_far=db.objects.new('Far dunes',far_dunes());COL['09'].objects.link(_far)
for k in range(3):
 b=Batch(80+k)
 for x,w,h in ((0,1.,1.),(-.85,.62,.62),(.9,.7,.7),(.3,.5,1.35))[:3+k%2]:b.lathe([(1.02*w*42*cos(q),max(0,sin(q))*13*h) for q in np.linspace(0,1.5,7)],18,lambda p:mix('f2a58f','fff1d6',min(max(p.z/11,0),1)),at(x*42,0),True,(True,True),0,.42)
 kit['Evening cloud %d'%k]=b.save('Evening cloud %d'%k,cloud)
for j in range(11):a=j*tau/11+.3;put('Evening cloud %d'%(j%3),cos(a)*(900+60*(j%3)),sin(a)*(820+50*(j%4)),(150,215,185,260)[j%4],degrees(a)+90,(1.2,.9,1.5,1.05)[j%4],'09')
# ---- Big pieces from the folder pieces/: each .blend holds the meshes named here. Whatever isn't there yet keeps the layout's plain shape
import glob
mats={m.name:m for m in (clay,paint,wood,stone,brass)};PIECE={}
for f in sorted(glob.glob('pieces/*/*.blend')):
 if os.path.basename(os.path.dirname(f))=='the-drop':continue                 # models for The Drop: the game shows them during the event, they don't stand on the map
 with db.libraries.load(os.path.abspath(f)) as (have,want):want.objects=list(have.objects)
 for o in want.objects:
  if o.type!='MESH':continue
  n=re.sub(r'\.\d+$','',o.name);o.data.name=n;PIECE[n]=(o.data,int(o.get('solid','trim' not in n)),o.location.copy(),degrees(o.rotation_euler.z))
  for i,m in enumerate(o.data.materials):o.data.materials[i]=mats[re.sub(r'\.\d+$','',m.name)]
  db.objects.remove(o)
def piece(n,x,y,z,turn=0.,c='06'):
 """The solid part and its trim. Says whether the piece is there."""
 for q in (n,n+' • trim'):
  if q in PIECE:kit[q]=PIECE[q][0];put(q,x,y,z,turn,1.,c,PIECE[q][1])
 return n in PIECE
def gone(*names):
 for o in list(s.objects):
  if o.type=='MESH' and o.name.startswith(names):db.objects.remove(o)
gx_,gy_=plan['gate']
if piece('Harbour lock',gx_,gy_,ht(gx_,gy_)):gone('Race post','Arch • gate')
if 'LOCK • rising barrier' in PIECE:o=s.objects['LOCK • rising barrier'];o.data=PIECE['LOCK • rising barrier'][0];o.location=(gx_,gy_,ht(gx_,gy_));o.rotation_euler=(0,0,0)
for x,y,z_,t in plan['ferries']:piece('Sand ferry',x,y,z_,t)
cx_,cy_=plan['cannon'];can=next(o for o in s.objects if o.name.startswith('Blowhole'))
if piece('Express ferry',cx_,cy_,ht(cx_,cy_)):gone('Spring • base','Spring • muzzle')
else:                                                                  # the trigger itself is never drawn in the game
 o=db.objects.new('Spring • barrel',can.data.copy());o.data.name='Spring • barrel';COL['07'].objects.link(o);o.matrix_world=can.matrix_world;o['solid']=0
if piece('Express ferry landing',*plan['catch'],ht(*plan['catch'])+.03):gone('Spring • landing')
mx_,my_,ml_,mw_,m0_,m1_=plan['mine_hall']
if [piece('Water mine portal',mx_+k*ml_/2,my_,m0_,0 if k<0 else 180) for k in (-1,1)][0]:gone('Mine portal')
x,y,t,z_=plan['submarine'];piece('Submarine Optimist',x,y,z_,t)
if 'Regatta start' in PIECE:                                           # the start on the track; its stand and boats know where they belong around it
 rx,ry,rt,rs=plan['regatta'];zr=ht(rx,ry)
 for n,(me,hard,p_,t_) in PIECE.items():
  if not n.startswith('Regatta'):continue
  q=rot('Z',rt)@V((p_.x,p_.y,0));kit[n]=me;boat='boat' in n;put(n,rx+q.x,ry+q.y,(None if boat else zr+rs if 'stand' in n else zr),rt+t_,1.,'06',hard,.9 if boat else 0.)
# ---- The harbour corner
TAP=(72,-68);put('The Drip',*TAP,None,0,1,'06',1);zt=ht(*TAP);put('The Drip • drop',TAP[0],TAP[1]-15,zt+13.4-6.4,0,1.25,'07')
u,v=TAP[0],TAP[1]-15;put('Bathtub',u,v,None,25,1.15,lean=.8,sink=.06)
qx,qy=u+2.6,v-.6                                                       # one tidy line of buckets, waiting
for i in range(11):t=radians(-28+i*7.5);put('Drum bucket %d'%(i*3%4),qx,qy,None,r.uniform(0,360),(1.,.8,1.15,.9,1.5,.75,1.05,.85,1.25,.8,1.)[i],lean=.8,sink=.04);qx+=1.45*cos(t);qy+=1.45*sin(t)
put('Sign • next drop',88.5,-80.5,None,62)
put('Harbour gate',33.5,-119,3.6,0,1,'06',0);put('Harbour pier',35.,-117.6,3.66,12,1,'06',1);put('Pier posts',35.,-117.6,3.66,12,1,'06',0);put('Sign • no diving',69.2,-117.2,None,80,1.1)
put('Fishing boat Hope',40.5,-79.5,None,-24,1.,'06',1,0,11,-3,.35)
for k,(x,y,t,q) in enumerate([(57.5,-91.,18,8),(60.5,-95.4,34,-13),(59.,-86.2,-8,14)]):put('Rowing boat %d'%k,x,y,None,t,1.1,'06',0,.7,q,0,.1)
put('Rowing boat 1',92.,-107.5,None,205,1.1,'06',0,.8,-10,0,.12)
put('Lifeguard chair',96.5,-100.,None,-75,1.,'06',0,.2);put('Deck chairs',101.2,-97.,None,-95,1.1,'06',0,.7);put('Sign • tide',36.5,-108.,None,60,1.05)
for x,y,t in ((29.,-114.6,0),(-3.6,-123.4,180),(-31,-114.6,20)):put('Rain barrels',x,y,None,t,1.)
put('Sign • boat hire',10,-113.42,8.55);put('Sign • surf school',22,-113.42,8.55);put('Sign • surf school',-42,-113.42,8.55)
R=np.vstack([np.array(q)[:,:2] for q in plan['roads']+[plan['river']]])
for n,x,y,t,q,k in [('balanced 2',64.2,-65.6,20,.95,1),('balanced 1',80.5,-126.5,0,1.,1),('balanced 0',65,-187,0,1.05,1),('boulders 0',61.8,-189.,100,.75,1)]:put('Red rock • '+n,x,y,None,t,q,'03',k,.15,sink=.25)
# ---- Plants in groups: a tall one, some chunky ones, a skirt of flowers and grass
sites=np.array([q[1:3] for q in plan['sites']]);cones=np.array([q[:2] for q in plan['cones']]);count={}
busy=[(x,y,19) for x,y,_,_ in plan['ferries']]+[(*plan['submarine'][:2],18),(*plan['cannon'],13),(*plan['catch'],10),(*plan['gate'],15),(plan['regatta'][0],plan['regatta'][1],17),(*plan['regatta_stand'],14)]+[(x,plan['mine_hall'][1]+y,9) for x in range(-174,-98,8) for y in (-8,0,8)]+[(x,14,13) for x in range(120,212,9)]+[(m+k*36,plan['mine_hall'][1],13) for m in plan['mine_hall'][:1] for k in (-1,1)]   # the big pieces
def free(x,y,m=6.5):return not(abs(x)<15 and abs(y)<74) and np.hypot(*(R-(x,y)).T).min()>m+1 and np.hypot(*(sites-(x,y)).T).min()>7.2 and np.hypot(*(cones-(x,y)).T).min()>13 and all(hypot(x-a,y-b)>q for a,b,q in busy) and normal(x,y,.6).z>.72
def plant(n,x,y,size=1.,gap=.6,lean=.25):
 if not free(x,y):return
 busy.append((x,y,gap*size));put(n+'_LOD0',x,y,None,r.uniform(0,360),size*r.uniform(.88,1.14),'04' if n.startswith('Joshua') else '05',1 if n.startswith('Joshua') else 0,lean,sink=.06);count[n[:-3]]=count.get(n[:-3],0)+1
def group(x,y,w,tall,mid,skirt,ang=0.):
 """Around (x, y), about w metres across, stretched along ang."""
 def spot(q):a=r.uniform(0,tau);d=q*sqrt(r.random())*w;e,f=d*cos(a),d*sin(a)*.5;c,k=cos(radians(ang)),sin(radians(ang));return x+e*c-f*k,y+e*k+f*c
 for n in tall:plant(n,*spot(.45),r.uniform(.95,1.2),1.9)
 for n,m in mid:
  for i in range(m):plant('%s_%02d'%(n,r.randrange(3)),*spot(.8),r.uniform(.9,1.35),1.25)
 for n,m in skirt:
  for i in range(m):plant('%s_%02d'%(n,r.randrange(3)),*spot(1.1),r.uniform(.8,1.3),.72)
J,O2='Joshua_00','Ocotillo_00'
GROUPS=[(63,-71,5,[J],[('Barrel',2),('Paddle',1)],[('Marigold',9),('Goldgrass',6)],0),(82,-67,6,['Joshua_01',O2],[('Paddle',3)],[('Marigold',10),('Goldgrass',7)],0),(108,-82,7,[O2],[('Barrel',3),('Paddle',1)],[('Marigold',9),('Goldgrass',9)],80),
 (111,-104,7,['Ocotillo_01'],[('Paddle',2),('Barrel',1)],[('Marigold',11),('Goldgrass',8)],30),(100,-126.5,8,['Ocotillo_01'],[('Paddle',2),('Barrel',2)],[('Marigold',10),('Goldgrass',8)],20),(75,-128,6,[O2],[('Barrel',2)],[('Goldgrass',9),('Marigold',5)],0),
 (33,-69,6,[O2],[('Paddle',2)],[('Marigold',7),('Goldgrass',6)],0),(38,-128,4,['Ocotillo_01'],[('Barrel',2)],[('Marigold',7),('Goldgrass',3)],0),(29.6,-90,3.,[],[('Paddle',2)],[('Marigold',5),('Goldgrass',4)],90),(66,-190,8,[J],[('Barrel',2),('Paddle',2)],[('Marigold',9),('Goldgrass',9)],60),
 (54,-184,5,[O2],[('Paddle',1)],[('Goldgrass',8),('Marigold',5)],0),(112,-172,8,[O2],[('Barrel',2)],[('Marigold',8),('Goldgrass',8)],10),(40,-196,8,[],[],[('Goldgrass',14)],20),(8,-200,8,[],[],[('Goldgrass',12)],0),(76,-101,3,[],[],[],0),(90,-97,4,[],[],[('Goldgrass',8)],60),
 (118,-128,6,[O2],[('Barrel',2)],[('Marigold',7),('Goldgrass',5)],10),(-68,-119,3,[],[('Paddle',1)],[('Marigold',4)],90)]
for q in GROUPS:group(*q)
for x,y in ((82,-99),(24,-118),(52,-170),(104,-99)):put('Tumbleweed_00_LOD0',x,y,ht(x,y)+.85,r.uniform(0,360),1.,'05')
# ---- The rest of the map. Every corner has something of its own to steer by
exec(open('look/places.py',encoding='utf8').read())
# The shipping lane: buoys on both sides of the racetrack, which you can knock over
Q=np.array(plan['river'])[:,:2];step=int(len(Q)/14)
for i in range(14):
 q=Q[(i*step+20)%len(Q)];e=Q[(i*step+28)%len(Q)]-q;e/=np.hypot(*e)
 for k in (0,1):
  x,y=q[0]-e[1]*8.6*(1-2*k),q[1]+e[0]*8.6*(1-2*k)
  if np.hypot(*(np.vstack([np.array(w)[:,:2] for w in plan['roads']])-(x,y)).T).min()>9:put('Drum buoy %d'%k,x,y,None,r.uniform(0,360),1.,'07',0,.6,sink=-.02)
# Plants for the whole map: groups 27 m apart or more, on firm ground, each region with its own favourites
P0=random.Random(41);done=[(q[0],q[1]) for q in GROUPS];kinds=dict(s=(['Ocotillo_00'],[('Barrel',2),('Paddle',1)],[('Marigold',6),('Goldgrass',5)]),e=(['Ocotillo_01'],[('Barrel',3)],[('Marigold',8),('Goldgrass',2)]),n=([],[('Paddle',3)],[('Goldgrass',8),('Marigold',2)]),w=(['Ocotillo_00','Ocotillo_01'],[('Paddle',1),('Barrel',1)],[('Goldgrass',7),('Marigold',3)]))
for _ in range(9000):
 if len(done)>len(GROUPS)+74:break
 x,y=P0.uniform(-335,335),P0.uniform(-252,276)
 if A[int(y-Y0),int(x-X0)]>.25 or any(hypot(x-a,y-b)<27 for a,b in done) or (-68<x<36 and -152<y<-90) or normal(x,y,2.).z<.86 or not free(x,y,8) or any(hypot(x-m[0],y-m[1])<m[2]-1 for m in plan['mesas']):continue
 a=degrees(atan2(y,x));k='e' if -45<a<=45 else 'n' if 45<a<=135 else 's' if -135<=a<=-45 else 'w';tall,mid,skirt=kinds[k];done.append((x,y));group(x,y,P0.uniform(5,8),tall if P0.random()<.6 else [],mid,skirt,P0.uniform(0,180))
for i in range(260):                                                   # single tufts along the dune shores
 x,y=P0.uniform(-335,335),P0.uniform(-252,276)
 if .3<A[int(y-Y0),int(x-X0)]<.75:
  for _ in range(3):plant('Goldgrass_%02d'%P0.randrange(3),x+P0.uniform(-2.5,2.5),y+P0.uniform(-2.5,2.5),P0.uniform(.8,1.3))
exec(open('look/light.py',encoding='utf8').read())
for m in green.values():m.use_fake_user=True
for n,m in kit.items():m.use_fake_user=True
bpy.ops.outliner.orphans_purge(do_recursive=True)
for f in list(db.fonts):db.fonts.remove(f)
json.dump(dict(hulls=hulls),open('work/hulls.json','w'))
tri=lambda m:sum(len(p.vertices)-2 for p in m.polygons);print('KIT',{n:tri(m) for n,m in kit.items()});print('PLANTS',{n:tri(m) for n,m in green.items()});print('COUNT',count);tot=sum(tri(o.data) for o in s.objects if o.type=='MESH');print('TOTAL triangles',tot,'ground',tri(g.data),'materials',len({m.name for o in s.objects if o.type=='MESH' for m in o.data.materials if m}),'objects',len(s.objects))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.getenv('SAVE_AS','work/look.blend')),compress=True);bad=sorted({o.data.name for o in s.objects if o.type=='MESH' and re.search(r'(house|Roof|rock|butte|Bucket|LOD0).*\.\d+$',o.data.name)});assert not bad,bad;print('BUILT',round(time.time()-t0),'s')
# The plants on their own, in the nursery's format: export_plants.py in the game reads every .blend of a folder
extra=set(green.values())
for n,h in hulls.items():
 for i,p in enumerate(h):m=db.meshes.new('UCX_%s_%02d'%(n,i+1));m.from_pydata([tuple(map(float,q)) for q in p],[],[(0,1,2)]);extra.add(m)
os.makedirs('look/plants',exist_ok=True);db.libraries.write(os.path.abspath('look/plants/Desert.blend'),extra,compress=True);print('PLANT FILE',len(extra))
