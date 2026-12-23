"""Dress Redwater: new ground, rock, town, harbour and plants on top of the layout.

  blender -b map-redwater.blend -P look/build.py          writes look.blend; the layout file stays as it is

Works by name. The ground material, the houses, the humps and the horizon replace the plain ones on the whole map.
Only the corner east of the town (the harbour) is dressed with everything. Its places are the lists below."""
import bpy,sys,os,json,re,time,numpy as np
sys.path[:0]=['look'];import ground,rocks,town,harbour,flora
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
 if m.name.startswith(('Mining house','Roof ')):m.name='layout '+m.name
kit={};kit.update(rocks.make(stone));kit.update(town.make(clay,paint,wood));kit.update(harbour.make(paint,wood,brass,wet));green,hulls=flora.make(leaves)
kit['Tumbleweed roll']=None;del kit['Tumbleweed roll']
# ---- Whole map: same names, new shapes
old={o.name for o in s.objects}
for o in list(s.objects):
 if o.type!='MESH':continue
 n=o.data.name.split('.')[0].removeprefix('layout ')
 if n.startswith('Mining house'):low=o.location.z<13.5;o.data=kit[re.match(r'Mining house \d',n)[0]+('' if low else ' tall')]
 elif n in('Roof wedge','Roof bridge'):o.data=kit[n]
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
for k in range(3):
 b=Batch(80+k)
 for x,w,h in ((0,1.,1.),(-.85,.62,.62),(.9,.7,.7),(.3,.5,1.35))[:3+k%2]:b.lathe([(1.02*w*42*cos(q),max(0,sin(q))*13*h) for q in np.linspace(0,1.5,7)],18,lambda p:mix('f2a58f','fff1d6',min(max(p.z/11,0),1)),at(x*42,0),True,(True,True),0,.42)
 kit['Evening cloud %d'%k]=b.save('Evening cloud %d'%k,cloud)
for j in range(11):a=j*tau/11+.3;put('Evening cloud %d'%(j%3),cos(a)*(900+60*(j%3)),sin(a)*(820+50*(j%4)),(150,215,185,260)[j%4],degrees(a)+90,(1.2,.9,1.5,1.05)[j%4],'09')
# ---- The harbour corner
TAP=(72,-68);put('The Drip',*TAP,None,0,1,'06',1);zt=ht(*TAP);put('The Drip • drop',TAP[0],TAP[1]-15,zt+13.4-6.4,0,1.25,'07')
u,v=TAP[0],TAP[1]-15;put('Bathtub',u,v,None,25,1.15,lean=.8,sink=.06)
qx,qy=u+2.6,v-.6                                                       # one tidy line of buckets, waiting
for i in range(11):t=radians(-28+i*7.5);put('Bucket %d'%(i*3%4),qx,qy,None,r.uniform(0,360),(1.,.8,1.15,.9,1.5,.75,1.05,.85,1.25,.8,1.)[i],lean=.8,sink=.04);qx+=1.45*cos(t);qy+=1.45*sin(t)
put('Sign • next drop',88.5,-80.5,None,62)
put('Harbour gate',33.5,-119,7.,0,1,'06',0);put('Harbour pier',35.,-117.6,7.06,12,1,'06',1);put('Pier posts',35.,-117.6,7.06,12,1,'06',0);put('Sign • no diving',69.2,-117.2,None,80,1.1)
put('Fishing boat Hope',40.5,-79.5,None,-24,1.,'06',1,0,11,-3,.35)
for k,(x,y,t,q) in enumerate([(57.5,-91.,18,8),(60.5,-95.4,34,-13),(59.,-86.2,-8,14)]):put('Rowing boat %d'%k,x,y,None,t,1.1,'06',0,.7,q,0,.1)
put('Rowing boat 1',92.,-107.5,None,205,1.1,'06',0,.8,-10,0,.12)
put('Lifeguard chair',96.5,-100.,None,-75,1.,'06',0,.2);put('Deck chairs',101.2,-97.,None,-95,1.1,'06',0,.7);put('Sign • tide',36.5,-108.,None,60,1.05)
for x,y,t in ((29.,-114.6,0),(-3.6,-123.4,180),(-31,-114.6,20)):put('Rain barrels',x,y,None,t,1.)
put('Sign • boat hire',10,-113.42,11.95);put('Sign • surf school',22,-113.42,11.95);put('Sign • surf school',-42,-113.42,11.95)
R=np.vstack([np.array(q)[:,:2] for q in plan['roads']+[plan['river']]])
for n,x,y,t,q,k in [('balanced 2',64.2,-65.6,20,.95,1),('balanced 1',80.5,-126.5,0,1.,1),('balanced 0',65,-187,0,1.05,1),('boulders 0',61.8,-189.,100,.75,1)]:put('Red rock • '+n,x,y,None,t,q,'03',k,.15,sink=.25)
# ---- Plants in groups: a tall one, some chunky ones, a skirt of flowers and grass
sites=np.array([q[1:3] for q in plan['sites']]);cones=np.array([q[:2] for q in plan['cones']]);busy=[];count={}
def free(x,y,m=6.5):return np.hypot(*(R-(x,y)).T).min()>m+1 and np.hypot(*(sites-(x,y)).T).min()>7.2 and np.hypot(*(cones-(x,y)).T).min()>13 and all(hypot(x-a,y-b)>q for a,b,q in busy) and normal(x,y,.6).z>.72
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
for q in [(63,-71,5,[J],[('Barrel',2),('Paddle',1)],[('Marigold',9),('Goldgrass',6)],0),(82,-67,6,['Joshua_01',O2],[('Paddle',3)],[('Marigold',10),('Goldgrass',7)],0),(108,-82,7,[O2],[('Barrel',3),('Paddle',1)],[('Marigold',9),('Goldgrass',9)],80),
 (111,-104,7,['Ocotillo_01'],[('Paddle',2),('Barrel',1)],[('Marigold',11),('Goldgrass',8)],30),(100,-126.5,8,['Ocotillo_01'],[('Paddle',2),('Barrel',2)],[('Marigold',10),('Goldgrass',8)],20),(75,-128,6,[O2],[('Barrel',2)],[('Goldgrass',9),('Marigold',5)],0),
 (33,-69,6,[O2],[('Paddle',2)],[('Marigold',7),('Goldgrass',6)],0),(38,-128,4,['Ocotillo_01'],[('Barrel',2)],[('Marigold',7),('Goldgrass',3)],0),(29.6,-90,3.,[],[('Paddle',2)],[('Marigold',5),('Goldgrass',4)],90),(66,-190,8,[J],[('Barrel',2),('Paddle',2)],[('Marigold',9),('Goldgrass',9)],60),
 (54,-184,5,[O2],[('Paddle',1)],[('Goldgrass',8),('Marigold',5)],0),(112,-172,8,[O2],[('Barrel',2)],[('Marigold',8),('Goldgrass',8)],10),(40,-196,8,[],[],[('Goldgrass',14)],20),(8,-200,8,[],[],[('Goldgrass',12)],0),(76,-101,3,[],[],[],0),(90,-97,4,[],[],[('Goldgrass',8)],60),
 (118,-128,6,[O2],[('Barrel',2)],[('Marigold',7),('Goldgrass',5)],10),(-68,-119,3,[],[('Paddle',1)],[('Marigold',4)],90)]:group(*q)
for x,y in ((82,-99),(24,-118),(52,-170),(104,-99)):put('Tumbleweed_00_LOD0',x,y,ht(x,y)+.85,r.uniform(0,360),1.,'05')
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
