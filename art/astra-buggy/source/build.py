import bpy,math,os,sys,random
from math import *
from mathutils import Vector as V, Matrix as M, Quaternion as Q
from collections import Counter
import bmesh
random.seed(42)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.unit_settings.system='METRIC'
s.render.engine='CYCLES'
s.cycles.samples=int(os.getenv('SPP','4'));s.cycles.use_denoising=True
s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;s.cycles.glossy_bounces=3;s.cycles.sample_clamp_indirect=4
s.render.resolution_x=1600;s.render.resolution_y=1000;s.render.resolution_percentage=int(os.getenv('SIZE','53'))
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.41
s.world=bpy.data.worlds.new('Caribbean • sky')
s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.56,.8,1,1)
s.world.node_tree.nodes.get('Background').inputs[1].default_value=.62
car=bpy.data.collections.new('SUNSKIPPER 05 | Game mesh'); s.collection.children.link(car)
scene=bpy.data.collections.new('Shore | Studio');s.collection.children.link(scene)
coll=car
mats={};uvmaps={}
def rgb(h):
 h=h.strip('#');return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))+(1,)
def mat(n,c='ffffff',metal=0,rough=.4,tex=None,light=0,coat=0,uv=None):
 m=mats[n]=bpy.data.materials.new(n);m.use_nodes=True
 m.diffuse_color=rgb(c)
 nt=m.node_tree;p=nt.nodes.get('Principled BSDF');b=p.inputs
 b['Base Color'].default_value=rgb(c);b['Metallic'].default_value=metal;b['Roughness'].default_value=rough
 b['Coat Weight'].default_value=coat;b['Coat Roughness'].default_value=.2
 if light:b['Emission Color'].default_value=rgb(c);b['Emission Strength'].default_value=light
 if tex:
  t=nt.nodes.new('ShaderNodeTexImage');t.location=(-510,290);t.image=bpy.data.images.load(os.path.abspath('maps/'+tex+'.png'),check_existing=True)
  nt.links.new(t.outputs[0],b['Base Color'])
  if os.path.isfile('maps/'+tex+'_mr.png'):
   def read(suffix,y):
    node=nt.nodes.new('ShaderNodeTexImage');node.location=(-836,y)
    node.image=bpy.data.images.load(os.path.abspath('maps/'+tex+suffix+'.png'),check_existing=True)
    node.image.colorspace_settings.name='Non-Color';return node.outputs[0]
   sep=nt.nodes.new('ShaderNodeSeparateColor');sep.location=(-430,-80);nt.links.new(read('_mr',-54),sep.inputs[0])
   nt.links.new(sep.outputs[1],b['Roughness']);nt.links.new(sep.outputs[2],b['Metallic'])
   nm=nt.nodes.new('ShaderNodeNormalMap');nm.location=(-430,-330)
   nt.links.new(read('_n',-406),nm.inputs[1]);nt.links.new(nm.outputs[0],b['Normal'])
  if not uv:uv=.48
  uvmaps[n]=uv
 return n
rub=mat('01 | Basalt • rubber','282932',0,.77,'rubber')
tire=mat('02 | Sand Cat • raised print','272935',0,.74,'tyre',uv='wheel')
bar=mat('03 | Petrol • powdercoat','1c2b37',.46,.34,'tube',coat=.23)
steel=mat('04 | Brushed steel','acb6bc',.78,.31,'alloy')
dark=mat('05 | Blackened titanium','364353',.62,.33)
chrome=mat('06 | Polished lips','d5e6eb',.88,.19)
ink=mat('07 | Recess','0b121a',.1,.68)
gold=mat('08 | Anodized honey','ff9816',.55,.26,coat=.28)
yellow=mat('09 | Saffron','ffad09',.15,.28,coat=.52)
red=mat('10 | Hot pepper','ff4610',.17,.29,coat=.39)
white=mat('11 | Warm porcelain','fff1cf',.12,.29,coat=.31)
blue=mat('12 | Pacific','00b4ab',.2,.27,'carib',coat=.51)
seat=mat('13 | Ballistic weave','1d3241',0,.76,'seat',uv=.24)
belt=mat('14 | Rescue webbing','ff481d',0,.62,'harness',uv=.28)
paint=mat('15 | Sunburst • clear','ffac00',.16,.28,'mango',coat=.65,uv='mango')
hood=mat('16 | Deck • 05','ffaa00',.16,.28,'bonnet',coat=.65,uv='hood')
side=mat('17 | Surfside • vinyl','00b3ad',.13,.32,'flanks',coat=.48,uv='side')
plate=mat('18 | Porcelain • registration','fff1d7',.15,.36,'plate',uv='plate')
flag=mat('19 | Regatta • twill','ffb924',0,.56,'flag',uv='flag')
logo=mat('20 | Break • cloisonne','ffaf15',.26,.26,'logo',uv='logo')
gauge=mat('21 | Instrument face','121c2a',.1,.3,'gauge',uv='gauge')
day=mat('22 | Daylight running light','fff9dc',.1,.22,light=2.15)
beam=mat('23 | Ice • lens','a9ecfc',.38,.16,light=.45,coat=.78)
stop=mat('24 | Brake • fresnel','ff1003',.2,.2,light=1.55,coat=.63)
amber=mat('25 | Turn • fresnel','ff8004',.18,.2,light=1,coat=.5)
ruby=mat('26 | Ruby • lens','a50f18',.34,.18,coat=.78)
objects=[];groups={};group='Frame'
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1))
def use(o,m):
 if m:o.data.materials.append(mats[m])
 coll.objects.link(o);objects.append(o)
 if coll==car:groups.setdefault(group,[]).append(o)
 return o
def mesh(n,v,f,m,sm=False,fix=True):
 d=bpy.data.meshes.new(n);d.from_pydata(v,[],f);d.update()
 if fix:
  bm=bmesh.new();bm.from_mesh(d);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:]);bm.to_mesh(d);bm.free()
 if sm:d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
 return use(bpy.data.objects.new(n,d),m)
def soften(o,b,seg=2):
 if b:
  md=o.modifiers.new('Radius','BEVEL');md.width=b;md.segments=seg;md.harden_normals=True;md.use_clamp_overlap=True
  md=o.modifiers.new('Surface','WEIGHTED_NORMAL');md.keep_sharp=True
 return o
def rot(o,q):
 if q is not None:
  if isinstance(q,Q):o.rotation_mode='QUATERNION';o.rotation_quaternion=q
  else:o.rotation_euler=q
 return o
def box(n,p,d,m,b=0,q=None,seg=2):
 a,h,c=[w/2 for w in d];v=[(i*a,j*h,k*c) for k in (-1,1) for j in (-1,1) for i in (-1,1)]
 o=mesh(n,v,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)],m);o.location=p
 if b:
  for face in o.data.polygons:face.use_smooth=True
 return rot(soften(o,b,seg),q)
def stitch(rows,N,wrap=False):
 return [(i*N+j,i*N+(j+1)%N,((i+1)%rows)*N+(j+1)%N,((i+1)%rows)*N+j) for i in range(rows-1+wrap) for j in range(N)]
def basis(a):
 a=V(a).normalized();u=(Y if abs(a.y)<.95 else Z).cross(a).normalized();return u,a.cross(u),a
def lathe(n,p,axis,profile,m,N=24,loop=False,caps=True):
 u,v,a=basis(axis);verts=[V(p)+a*h+(u*cos(t*tau/N)+v*sin(t*tau/N))*r for h,r in profile for t in range(N)]
 L=len(profile);f=stitch(L,N,loop)
 if not loop and caps:f.extend([tuple(range(N)),tuple(range(N*(L-1),N*L))])
 o=mesh(n,verts,f,m,True)
 if not loop and caps:
  for poly in o.data.polygons[-2:]:poly.use_smooth=False
 return o
def cyl(n,p,r,d,m,a=Z,N=16,b=0):
 p=V(p);h=d/2
 profile=[(-h,r),(h,r)] if not b else [(-h,r-b),(-h+b,r),(h-b,r),(h,r-b)]
 return lathe(n,p,a,profile,m,N)
def rod(n,p,t,r,m,N=12,b=0):
 a=V(t)-V(p);return cyl(n,(V(p)+V(t))/2,r,a.length,m,a,N,b)
def ring(n,p,a,r,w,m,N=28,K=7):
 return lathe(n,p,a,[(w*sin(t*tau/K),r+w*cos(t*tau/K)) for t in range(K)],m,N,True)
def ball(n,p,d,m,N=16,K=8,q=None):
 o=lathe(n,(0,0,0),Z,[(sin(pi*(t/K-.5))*d[2],max(.002,cos(pi*(t/K-.5)))*d[0]) for t in range(K+1)],m,N)
 for v in o.data.vertices:v.co.y*=d[1]/d[0]
 o.location=p;return rot(o,q)
def pathround(points,r,k=4):
 pp=list(map(V,points));out=[pp[0]]
 for a,b,c in zip(pp,pp[1:],pp[2:]):
  dist=min(r,(b-a).length*.44,(c-b).length*.44);e=b+(a-b).normalized()*dist;f=b+(c-b).normalized()*dist
  for j in range(k+1):
   t=j/k;out.append(e*(1-t)**2+2*b*t*(1-t)+f*t*t)
 return out+[pp[-1]]
def tube(n,pts,r,m,N=10,rnd=0):
 pp=pathround(pts,rnd) if rnd else list(map(V,pts));vs=[]
 for i,p in enumerate(pp):
  a=(pp[min(i+1,len(pp)-1)]-pp[max(0,i-1)]).normalized()
  if i==0:u=basis(a)[0]
  else:u=(u-a*u.dot(a)).normalized()
  v=a.cross(u)
  vs.extend([p+r*(u*cos(t*tau/N)+v*sin(t*tau/N)) for t in range(N)])
 f=stitch(len(pp),N)+[tuple(range(N)),tuple(range(len(vs)-N,len(vs)))]
 return mesh(n,vs,f,m,True)
def smooth(P,steps=3):
 p=[V(i) for i in P];out=[]
 for i in range(len(p)-1):
  a,b,c,d=p[max(i-1,0)],p[i],p[i+1],p[min(i+2,len(p)-1)]
  for j in range(steps):
   t=j/steps;out.append((2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)/2)
 return out+[p[-1]]
def loft(n,rows,m,cap=True):
 N=len(rows[0]);L=len(rows);f=stitch(L,N)
 if cap:f+=[tuple(range(N)),tuple(range((L-1)*N,L*N))]
 return mesh(n,sum(rows,[]),f,m,True)
def brace(n,p,t,w,h,m,b=.005):
 a=V(t)-V(p);return box(n,(V(p)+V(t))/2,(w,h,a.length),m,b,Z.rotation_difference(a.normalized()))
def hexnut(p,a,r=.013,m=steel):return cyl('Flange bolt',p,r,.012,m,a,6)
def badge(p,a,r,m,N=32):
 u,v,w=basis(a)
 if abs(w.y)>.95:u=X if w.y<0 else -X;v=w.cross(u)
 o=cyl('Enamel',V(p)-w*.008,r,.018,ink,w,N)
 o.data.materials.append(mats[m]);f=max(o.data.polygons,key=lambda f:f.normal.dot(w));f.material_index=1
 l=o.data.uv_layers.new(name='UVMap')
 for li in f.loop_indices:
  point=o.data.vertices[o.data.loops[li].vertex_index].co-V(p)
  l.data[li].uv=(.5+u.dot(point)/r*.5,.5+v.dot(point)/r*.5)
 return o
wheels={}
for end,y,x,R,W,z in [('F',-1.045,.988,.494,.435,.493),('R',1.04,.988,.57,.52,.569)]:
 for j in [-1,1]:
  group='Wheel_'+end+('L' if j<0 else 'R');p=wheels[group]=V((j*x,y,z));a=j*X;h=W/2
  prof=[(-.79,.48),(-.95,.53),(-1,.7),(-.94,.84),(-.79,.922),(-.64,.936),(0,.945),(.64,.936),(.79,.922),(.94,.84),(1,.735),(.996,.657),(.96,.555),(.88,.514),(.74,.48)]
  o=lathe('Sand Cat | high flotation',p,a,[(t*h,r*R) for t,r in prof],rub,56,True)
  o.data.materials.append(mats[tire])
  for poly in o.data.polygons:
   if 8<=poly.index//56<=13:poly.material_index=1
  vs=[];fs=[]
  count=26 if end=='F' else 28
  for i in range(count):
   for row in range(4):
    sign=[-1,-1,1,1][row];outside=row in (0,3)
    t=tau*(i+[0,.56,.21,.6][row])/count
    if outside: shape=[(.392,-.28),(.59,-.35),(.91,-.27),(.982,-.11),(.955,.22),(.72,.305),(.655,.20),(.44,.275)]
    else:shape=[(-.05,-.31),(.145,-.295),(.404,-.13),(.375,.29),(.2,.33),(.115,.23),(-.036,.205),(-.10,.085)]
    start=len(vs)
    for l in range(3):
     for f,g in shape:
      if l==2:f=.90*f+.1*(.68 if outside else .17);g*=.84
      d=t+g*tau/count
      rr=(.90 if l==0 else (.984 if l==1 else 1))-max(0,f-.65)*(.43 if l==0 else .24)
      vs.append(p+a*(sign*h*f)+R*rr*(Z*cos(d)+Y*sin(d)))
    fs.extend([tuple(start+k for k in face) for face in stitch(3,8)+[tuple(range(8)),tuple(range(16,24))]])
  o=mesh('Directional staggered shoulder blocks',vs,fs,rub)
  for rr,th in [(.565,.0055),(.775,.004)]:ring('Mould line',p+a*h*(.96 if rr<.6 else .986),a,R*rr,th,rub,48,5)
  r=R*.524
  lathe('Deep dish barrel',p,a,[(-h*.83,r*.93),(-h*.78,r),(h*.91,r),(h*.966,r*.98),(h*.966,r*.83),(h*.8,r*.78),(-h*.78,r*.78)],dark,40,True)
  lathe('Forged beadlock',p,a,[(h*.93,r*1.05),(h*.99,r*1.035),(h,r*.84),(h*.95,r*.81),(h*.89,r*.84)],gold,48,True)
  ring('Bead polish',p+a*h*.99,a,r*.833,.006,chrome,40,6)
  cyl('Ventilated disc',p+a*.018,r*.755,.027,steel,a,32)
  cyl('Hat',p+a*.067,r*.35,.129,dark,a,20)
  wheel_group=group;group='Caliper_'+group[-2:] 
  box('Caliper',p+a*.05+Y*r*.59,(.09,.084,.194),red,.024)
  group=wheel_group
  for i in range(16):
   t=i*tau/16;v=Z*cos(t)+Y*sin(t)
   hexnut(p+a*h+v*r*.937,a,.012,dark)
   cyl('Drilled rotor',p+a*.032+v*r*.65,.011,.003,ink,a,7)
  for i in range(6):
   t=i*tau/6;v=Z*cos(t)+Y*sin(t);u=a.cross(v)
   rows=[]
   for f,k,w in [(.18,.75,.135),(.36,.76,.13),(.73,.91,.085),(.88,.94,.11)]:
    C=p+a*k*h+v*r*f+u*r*(f-.32)*.16
    rows.append([C+u*r*w*b+a*c for b,c in [(-1,-.045),(1,-.045),(1,-.008),(.76,.003),(-.76,.003),(-1,-.008)]])
   loft('Forged swept spoke',rows,bar)
   brace('Machined face',p+a*(.766*h+.002)+v*r*.37,p+a*(.928*h+.002)+v*r*.78+u*r*.073,.022,.012,steel,.003)
   hexnut(p+a*(.815*h+.014)+r*.304*v,a,.014,chrome)
  cyl('Center bell',p+a*h*.67,r*.37,h*.37,bar,a,24,.009)
  cyl('Lock',p+a*h*.88,r*.226,.04,blue,a,12,.005)
  cyl('Bearing',p+a*h*.987,r*.144,.025,gold,a,8,.006)
  group='Running gear'
  cyl('CV shaft',V((j*.535,y,z)),.057,1.064,dark,X)
  cyl('Hub carrier',p-a*h,.117,.124,bar,X)
  for k in range(5):cyl('Neoprene boot',V((j*(x-h-.044-.023*k),y,z)),.103-.009*k,.019,rub,X,14)
  for level in [-1,1]:
   for fore in [-1,1]:
    rod('A-arm',(j*.28,y+fore*.235,z+.107*level),(j*(x-h+.015),y,z+.122*level),.034,bar)
    if level==fore==1:rod('Tie rod',(j*.37,y+.16,z+.01),(j*(x-h),y+.084,z+.025),.017,steel)
  A=V((j*(x-h-.18),y-.10,z-.088));B=V((j*.41,y-.055,z+.45));v=(B-A).normalized();u,w,_=basis(v)
  rod('Coilover piston',A,B,.028,chrome);rod('Damper',A.lerp(B,.35),B,.046,dark)
  for t in [.19,.88]:cyl('Coil stop',A.lerp(B,t),.082,.035,gold,v,16,.006)
  tube('Progressive coil',[A.lerp(B,.21+.65*i/88)+.067*(u*cos(tau*7*i/88)+w*sin(tau*7*i/88)) for i in range(89)],.0145,red,7)
  for t in [A,B]:cyl('Damper clevis',t,.053,.097,steel,Y,12,.007)
group='Tub and rails'
box('Tub • pan',(0,0,.444),(1.06,1.465,.221),bar,.093,seg=4)
box('Keel',(0,0,.40),(.78,3.05,.21),dark,.081,seg=3)
box('Footwell',(0,-.588,.773),(1.014,.48,.63),bar,.093,seg=4)
box('Bulkhead',(0,.578,.823),(1.194,.33,.733),bar,.097,seg=4)
for j in [-1,1]:
 tube('Main spar',[(j*.49,-1.58,.45),(j*.48,-.78,.397),(j*.55,-.61,.351),(j*.55,.59,.351),(j*.42,1.5,.44)],.053,bar,12,.125)
 tube('Shock tower',[(j*.296,-1.36,.475),(j*.408,-1.13,.944),(j*.406,-.717,.796)],.047,dark,10,.13)
 rod('Rear hardpoint',(j*.295,.56,.51),(j*.435,1.016,1.051),.064,dark)
 box('Crawler step',(j*.675,-.022,.376),(.273,.957,.102),bar,.048,seg=3)
 tube('Nerf bar',[(j*.57,-.512,.48),(j*.835,-.36,.417),(j*.835,.293,.417),(j*.57,.479,.54)],.038,steel,10,.125)
 for k in range(6):box('Grip',(j*.726,-.30+k*.112,.43),(.13,.055,.017),rub,.007,seg=1)
 # hourglass doors
 rows=[]
 for y,w,z,b in smooth([(-.73,.536,1.075,.52),(-.527,.67,1.056,.451),(-.34,.708,.933,.43),(-.076,.706,.882,.43),(.19,.70,.917,.43),(.386,.69,1.041,.473),(.555,.594,1.159,.66),(.69,.526,1.165,.87)],3):
  rows.append([(j*x,y,k) for x,k in [(w-.172,b+.055),(w-.094,b),(w-.057,b+.013),(w-.034,b+.044),(w,(b+z)*.5),(w,z-.053),(w-.016,z-.018),(w-.056,z),(w-.131,z-.012),(w-.15,z-.06)]])
 loft('Surf scallop • race graphic',rows,side)
 tube('Cockpit bolster',[(j*(r[7][0]*j-.043),r[7][1],r[7][2]) for r in rows],.032,seat,9)
 for y,z in [(-.429,.803),(-.351,.508),(.294,.498),(.399,.923)]:
  cyl('Door fastener',(j*.678,y,z),.014,.043,steel,X,6)
 # continuous wing
 rows=[]
 prof=[(-1.588,.417,.787,.881),(-1.514,.381,.93,1.029),(-1.285,.39,1.021,1.126),(-1.041,.422,1.049,1.153),(-.784,.437,1.017,1.099),(-.562,.496,.921,1.005),(-.35,.543,.783,.921),(-.07,.579,.736,.866),(.182,.561,.754,.912),(.391,.544,.856,1.044),(.58,.51,1.006,1.176),(.844,.482,1.092,1.275),(1.074,.462,1.109,1.298),(1.342,.468,1.077,1.237),(1.53,.477,.996,1.107),(1.589,.485,.884,1.004)]
 for y,f,w,z in smooth(prof,4):
  rows.append([(j*(f+(w-f)*t),y,z+dz) for t,dz in [(0,-.062),(.02,-.018),(.095,.013),(.365,.032),(.645,.034),(.83,.023),(.935,.006),(.983,-.019),(1,-.047),(.995,-.076),(.962,-.091),(.898,-.091),(.84,-.054),(.39,-.04),(.15,-.061)]])
 loft('Sun rail • rolled lip',rows,paint)
 tube('Wing welt',[r[10] for r in rows],.014,bar,7)
 tube('Ivory tape',[r[7] for r in rows],.009,white,6)
group='Front clip'
rows=[]
for y,w,z,b in smooth([(-1.695,.387,.719,.579),(-1.661,.489,.771,.509),(-1.552,.547,.827,.47),(-1.271,.571,.929,.47),(-.906,.601,1.08,.63),(-.667,.618,1.143,.73),(-.482,.601,1.143,.78),(-.427,.55,1.086,.838)],4):
 top=[(w*t,y,z+d) for t,d in [(-1,-.104),(-.99,-.066),(-.93,-.024),(-.76,-.007),(-.47,.011),(0,.019),(.47,.011),(.76,-.007),(.93,-.024),(.99,-.066),(1,-.104)]]
 rows.append(top+[(w*.86,y,b+.056),(w*.744,y,b),(-w*.744,y,b),(-w*.86,y,b+.056)])
o=loft('Clamshell • racing stripes',rows,hood)
for j in [-1,1]:
 tube('Panel seam',[(r[3 if j<0 else 7]) for r in rows[6:-2]],.007,dark,7)
 for y,z in [(-.814,1.128),(-1.341,.93)]:
  cyl('Hood pin washer',(j*.352,y,z),.034,.018,dark,(0,-.32,1),16)
  hexnut((j*.352,y-.004,z+.012),Z,.017)
 # headlight
 p=V((j*.493,-1.601,.953));a=V((.122*j,-1,.097)).normalized()
 lathe('Headlight • bucket',p,a,[(-.327,.134),(-.248,.181),(-.178,.185),(-.092,.184),(-.023,.192),(.012,.182),(.027,.16)],paint,36)
 cyl('Lamp • gasket',p+a*.027,.164,.054,bar,a,36,.01)
 ring('Lamp • bezel',p+a*.059,a,.142,.013,chrome,40,8)
 cyl('Lamp • bowl',p+a*.056,.132,.016,dark,a,32)
 ring('Lamp • halo',p+a*.069,a,.114,.015,day,40,8)
 cyl('Projector',p+a*.069,.086,.024,ink,a,28,.01)
 ring('Projector • edge',p+a*.086,a,.073,.006,steel,28,6)
 lathe('Projector • lens',p,a,[(.081,.068),(.091,.062),(.102,.05),(.106,.028),(.107,.002)],beam,24)
 cyl('Indicator base',(j*.771,-1.538,.937),.058,.081,bar,-Y,20,.012)
 cyl('Indicator',(j*.771,-1.589,.937),.048,.032,amber,-Y,20,.01)
# smile
box('Lower jaw',(0,-1.546,.578),(1.013,.307,.345),paint,.124,seg=5)
box('Radiator mouth',(0,-1.686,.61),(.756,.079,.202),bar,.039,seg=4)
for i in range(3):box('Intake vane',(0,-1.731,.564+i*.052),(.581+i*.05,.033,.014),steel,.006)
for j in [-1,1]:
 rod('Bumper mount',(j*.34,-1.361,.432),(j*.34,-1.793,.475),.041,dark)
 ring('Recovery eye',(j*.312,-1.824,.444),Y,.061,.017,red,20,8)
 cyl('Tow base',(j*.312,-1.773,.49),.047,.102,steel,Y,12)
tube('Baja • bull bar',[(-.643,-1.526,.597),(-.637,-1.698,.543),(-.479,-1.797,.51),(0,-1.819,.49),(.479,-1.797,.51),(.637,-1.698,.543),(.643,-1.526,.597)],.052,bar,12,.145)
tube('Baja • nose guard',[(-.539,-1.762,.51),(-.427,-1.783,.747),(.427,-1.783,.747),(.539,-1.762,.51)],.029,steel,10,.082)
box('Skid tray',(0,-1.59,.365),(.823,.451,.074),steel,.032,(radians(-24),0,0))
for i in range(-3,4):box('Air dam slot',(i*.092,-1.68,.455),(.038,.183,.012),dark,.005,(radians(-24),0,0))
group='Cage'
for j in [-1,1]:
 tube('Main hoop',[(j*.592,.532,.557),(j*.611,.508,1.137),(j*.534,.384,1.874),(j*.364,.375,1.949),(0,.375,1.949)],.054,bar,12,.123)
 tube('A pillar',[(j*.579,-.552,.726),(j*.595,-.533,1.189),(j*.517,-.21,1.803),(j*.495,-.114,1.897),(j*.532,.39,1.9)],.045,bar,12,.095)
 tube('Flying stay',[(j*.555,.411,1.768),(j*.609,.576,1.737),(j*.648,1.243,1.225)],.044,bar,12,.12)
 rod('Hoop pad',(j*.6,.468,1.376),(j*.567,.426,1.626),.063,blue)
 for z in [1.393,1.59]:
  cyl('Pad keeper',(j*(.599-(z-1.393)*.13),.47-(z-1.393)*.18,z),.066,.028,white,(j*-.10,-.15,1))
 tube('Mirror arm',[(j*.59,-.45,1.321),(j*.742,-.438,1.321),(j*.788,-.421,1.389)],.016,steel,9,.036)
 box('Wing mirror',(j*.782,-.43,1.425),(.213,.112,.135),yellow,.048,(0,0,j*.23),4)
 box('Mirror seal',(j*.774,-.391,1.425),(.195,.047,.118),bar,.023,(0,0,j*.23),3)
 box('Convex glass',(j*.767,-.367,1.425),(.162,.01,.088),chrome,.005,(0,0,j*.23))
rod('Windscreen rail',(-.519,-.202,1.815),(.519,-.202,1.815),.044,bar)
rod('Harness rail',(-.588,.49,1.192),(.588,.49,1.192),.043,bar)
rod('Brow',(-.572,-.513,1.228),(.572,-.513,1.228),.035,bar)
for i in [-1.5,-.5,.5,1.5]:
 p=V((.249*i,-.139,1.96));a=V((.064*i,-1,.013)).normalized()
 rod('Roof lamp mount',p-Z*.146,p,.033,dark)
 cyl('Baja spot',p,.113,.115,bar,a,24,.021)
 cyl('Baja reflector',p+a*.061,.088,.025,day,a,24,.011)
 ring('Baja trim',p+a*.071,a,.092,.012,gold,24,6)
 for k in [-1,0,1]:rod('Rock guard',p+.077*a+X*.046*k-Z*(.096-.018*abs(k)),p+.077*a+X*.046*k+Z*(.096-.018*abs(k)),.006,bar,6)
group='Flight deck'
for j in [-1,1]:
 x=j*.296
 box('Bucket shell',(x,.093,.633),(.535,.565,.186),bar,.074,seg=4)
 box('Sea cushion',(x,.046,.72),(.485,.481,.146),seat,.07,seg=4)
 box('Back • shell',(x,.309,1.073),(.543,.18,.858),bar,.083,(-.185,0,0),4)
 box('Back • fabric',(x,.221,1.058),(.418,.153,.723),seat,.068,(-.185,0,0),4)
 for k in [-1,1]:
  box('Bolster',(x+.196*k,.162,1.047),(.113,.226,.602),blue,.055,(-.169,k*.053,0),4)
  box('Cushion valance',(x+.196*k,.042,.756),(.103,.482,.173),blue,.046,seg=3)
  box('Harness guide',(x+.10*k,.195,1.321),(.151,.086,.075),dark,.036,(-.17,0,0),3)
  box('Harness slot',(x+.10*k,.15,1.321),(.113,.04,.046),ink,.018)
  pts=[(x+k*w,y,z) for w,y,z in [(.101,.181,1.326),(.101,.111,1.309),(.107,.072,1.053),(.077,.034,.893),(.041,-.041,.821)]]
  for A,B in zip(pts,pts[1:]):brace('4 point restraint',A,B,.062,.014,belt,.004)
  box('Webbing buckle',(x+.106*k,.071,1.139),(.076,.028,.072),steel,.01,(-.175,0,0))
  box('Buckle bridge',(x+.106*k,.053,1.139),(.049,.012,.046),belt,.005,(-.175,0,0))
 cyl('Lap release',(x,-.046,.83),.059,.044,bar,(0,-1,1))
 cyl('Lap button',(x,-.064,.852),.032,.014,red,(0,-1,1))
 box('Headrest',(x,.396,1.517),(.383,.218,.287),seat,.088,(-.143,0,0),5)
 badge((x,.272,1.551),-Y,.065,logo)
box('Dash',(0,-.464,1.021),(1.201,.285,.292),seat,.084,seg=4)
for x in [-.35,-.164,.047,.19]:
 cyl('Dial lip',(x,-.317,1.059),.078,.045,steel,Y,24,.009);badge((x,-.293,1.059),Y,.069,gauge)
A=V((-.299,-.092,1.133));a=V((0,.861,.51)).normalized()
rod('Steering shaft',A-a*.398,A,.039,dark)
ring('Wheel • leather',A,a,.191,.024,seat,36,10)
for i in range(3):
 v=Q(a,tau*i/3+.5236)@X
 brace('Wheel • spoke',A,A+v*.183,.036,.022,steel)
cyl('Horn',A,.062,.067,bar,a,22,.01)
badge(A+a*.035,a,.045,logo)
box('Console',(0,-.002,.616),(.135,.558,.264),dark,.05)
rod('Shifter',(0,-.126,.621),(0,-.063,.965),.015,chrome);ball('Knob',(0,-.063,.965),(.044,.044,.054),gold)
group='Motor | Flat four'
box('Transaxle',(0,1.054,.629),(.56,.836,.446),dark,.113,seg=4)
box('Crankcase',(0,1.317,.768),(.446,.522,.566),steel,.085,seg=4)
box('Fan shroud',(0,1.216,1.052),(.903,.419,.502),blue,.153,seg=5)
box('Airbox',(0,.903,1.207),(.802,.311,.269),dark,.078,seg=4)
# rear plenum caps and slats
for j in [-1,1]:
 box('Rocker cover',(j*.32,1.337,.773),(.304,.454,.294),dark,.057,seg=3)
 for k in range(6):
  box('Cooling fins',(j*.351,1.39,.679+k*.037),(.28,.398,.017),steel,.007,seg=1)
 box('Valve cap',(j*.438,1.387,.773),(.127,.419,.269),red,.056,seg=4)
 for k in [-1,1]:
  tube('Ignition lead',[(j*(.114+k*.035),1.345,1.139),(j*(.33+k*.036),1.472,1.121+k*.035),(j*.426,1.451+k*.088,.912)],.013,red,8,.117)
  cyl('Plug cap',(j*.429,1.451+k*.088,.921),.027,.088,rub)
 for k in [-1,1]:
  tube('Stainless header',[(j*(.29+.103*k),1.293,.718),(j*(.29+.103*k),1.413,.543),(j*(.319+.103*k),1.592,.542),(j*.525,1.658,.659)],.043,steel,10,.076)
 # pipes behind bumper pointing out
 p=V((j*.537,1.628,.741));a=V((j*.164,.944,.288)).normalized()
 cyl('Silencer',p-a*.161,.133,.39,dark,a,24,.024)
 for h in [-.27,-.077]:
  cyl('Silencer band',p+a*h,.138,.035,chrome,a,24,.006)
 lathe('Megaphone',p,a,[(-.057,.096),(.007,.108),(.125,.136),(.178,.133),(.189,.122),(.183,.106),(.148,.102),(.078,.091)],steel,32,True)
 lathe('Bore',p,a,[(.182,.108),(.141,.106),(.003,.089)],ink,32,False,False)
 cyl('Baffle',p+a*.071,.112,.025,ink,a,24)
 ring('Exhaust lip',p+a*.17,a,.13,.009,chrome,32,6)
 ring('Heat tint',p+a*.102,a,.129,.008,gold,32,6)
# turbine
p=V((0,1.544,1.052))
cyl('Fan plenum',p-Y*.098,.259,.32,bar,Y,40,.025)
cyl('Fan • recess',p+Y*.064,.213,.022,ink,Y,40)
ring('Fan • rolled bell',p+Y*.076,Y,.229,.025,steel,40,8)
ring('Fan • accent',p+Y*.081,Y,.195,.007,gold,36,6)
for i in range(12):
 a=tau*i/12;v=Q(Y,a)@X;u=v.cross(Y)
 rows=[]
 for r,t in [(.052,.014),(.114,-.002),(.181,-.044)]:
  c=p+v*r+u*t+Y*.094
  rows.append([c+u*w+Y*h for w,h in [(-.019,-.015),(.015,.007),(.016,.016),(-.022,-.004)]])
 loft('Turbine vane',rows,blue)
 if i%2==0:hexnut(p+Y*.104+v*.229,Y,.012,dark)
cyl('Fan clutch',p+Y*.113,.079,.063,gold,Y,24,.011)
badge(p+Y*.147,Y,.061,logo)
# spoiler doubles as carrier for lights
group='Transom'
box('Transom',(0,1.241,1.296),(1.042,.465,.115),paint,.052,seg=4)
for j in [-1,1]:
 box('Tail fairing',(j*.606,1.515,1.114),(.513,.203,.208),paint,.098,seg=5)
 box('Taillight • rubber',(j*.632,1.589,1.082),(.45,.115,.204),bar,.055,seg=4)
 for k in [-1,1]:
  x=j*(.632+k*.101);r=.076 if k<0 else .068
  cyl('Stop • shell',(x,1.648,1.082),r+.013,.046,steel,Y,22,.009)
  cyl('Stop • lens',(x,1.674,1.082),r,.029,ruby,Y,24,.008)
  ring('Stop • halo',(x,1.693,1.082),Y,r*.775,.014,stop if k<0 else amber,24,7)
  cyl('Reflector',(x,1.694,1.082),r*.4,.012,stop if k<0 else ruby,Y,18)
 box('Duct surround',(j*.306,1.183,1.36),(.335,.409,.032),bar,.015,seg=3)
 for k in range(6):
  box('Louvre',(j*.306,1.028+.06*k,1.386),(.295,.053,.026),steel,.012,(-.34,0,0))
 rod('Wing pedestal',(j*.466,1.328,1.219),(j*.466,1.467,1.468),.042,dark)
 cyl('Deck clamp',(j*.466,1.394,1.336),.063,.044,steel)
 # tail bump rail gussets
 rod('Bumper foot',(j*.331,1.404,.383),(j*.396,1.783,.452),.043,bar)
tube('Tail hoop',[(-.575,1.501,.575),(-.641,1.747,.498),(-.502,1.819,.45),(.502,1.819,.45),(.641,1.747,.498),(.575,1.501,.575)],.048,bar,12,.102)
box('Tail skid',(0,1.629,.39),(.812,.446,.081),steel,.034,(.265,0,0))
for k in range(-2,3):box('Diffuser rib',(k*.134,1.712,.39),(.032,.258,.124),dark,.016,(.265,0,0))
box('Registration mount',(0,1.661,.68),(.485,.159,.246),bar,.041,seg=3)
box('Registration',(0,1.747,.68),(.449,.021,.197),plate,.009,seg=2)
for j in [-1,1]:
 for k in [-1,1]:hexnut((j*.194,1.759,.68+k*.07),Y,.008)
# skimboard tail wing
rows=[]
for i in range(33):
 t=pi*(i+.051)/32.102;x=-.858*cos(t);w=.155*sin(t)**.58;z=1.467+.048*(x/.858)**4
 rows.append([(x,1.465+w*q,z+v+q*.026) for q,v in [(-1,0),(-.91,.021),(-.6,.032),(.48,.023),(.95,.014),(1,-.003),(.92,-.017),(-.54,-.026),(-.9,-.019)]])
o=loft('Skimboard • ducktail',rows,blue)
o.data.materials.append(mats[white]);o.data.materials.append(mats[red])
for f in o.data.polygons:
 if f.index//9 in [6,9,22,25]:f.material_index=1
 if f.index//9 in [7,8,23,24]:f.material_index=2
tube('Skimboard • rail',[row[5] for row in rows],.008,white,6)

group='Cage'
# compact aerodynamic screen and visor
visor=mat('27 | Marine smoked screen','14485a',.62,.146,coat=.76)
rows=[]
for i in range(25):
 t=(i-12)/12;x=t*.579;y=-.584+.052*t*t
 rows.append([(x,y,1.174),(x,y+.082,1.343-.04*t*t),(x,y+.099,1.34-.04*t*t),(x,y+.018,1.174)])
loft('Flyscreen',rows,visor)
tube('Screen rail',[r[1] for r in rows],.013,steel,8)
tube('Screen rubber',[r[0] for r in rows],.018,bar,8)
for x in [-.486,-.207,.207,.486]:
 hexnut((x,-.555+.052*(x/.579)**2,1.213),-Y,.012,steel)
# cage junctions
for j in [-1,1]:
 for A,B,r in [((j*.58,-.533,1.17),(j*.566,-.472,1.315),.057),((j*.529,-.267,1.697),(j*.52,-.232,1.77),.053),((j*.619,.60,1.719),(j*.625,.68,1.658),.051),((j*.642,1.09,1.344),(j*.647,1.18,1.275),.057)]:
  rod('Cage clamp',A,B,r,dark,14,.006);v=V(B)-V(A)
  cyl('Clamp trim',V(A)+v*.66,r+.001,.014,gold,v,14)
 # quarter marker and front fill
 ball('Inner wing',(j*.453,-1.154,.979),(.151,.382,.156),paint,20,10)
 rod('Indicator pedestal',(j*.77,-1.568,.946),(j*.77,-1.411,.974),.061,paint)
 for i in range(3):
  x=.701+i*.081
  box('Gills',(j*x,-1.041,1.188-i*.004),(.026,.192,.014),dark,.006,(0,.047*j,-j*.16))
 # hood clasp
 for y,z in [(-.814,1.128),(-1.341,.929)]:
  rod('Latch pin',(j*.352,y,z-.048),(j*.352,y-.011,z+.013),.018,steel,10)
  ring('Latch loop',(j*.352,y-.014,z+.014),(0,-.33,1),.018,.004,chrome,12,5)
 # rear ends of roof spots
 for i in [.5,1.5]:
  p=V((j*.249*i,-.139,1.96));a=V((j*.064*i,-1,.013)).normalized()
  cyl('Heat shield',p-a*.059,.081,.022,dark,a,20,.009)
  for k in [-1,0,1]:box('Radiator fin',p-a*.073+Z*.033*k,(.117,.02,.011),bar,.004,(0,0,j*.064*i),1)
 # harness anchor behind
 for k in [-1,1]:
  x=j*.296+k*.109
  brace('Harness strap',(x,.45,1.336),(x,.537,1.185),.067,.017,belt)
 # deck support
 box('Airbox spacer',(j*.22,.852,1.191),(.214,.405,.181),dark,.044)
# striped bimini
rows=[]
for i in range(33):
 t=(i-16)/16;x=t*.515
 rows.append([(x,y,z-.028*t*t) for y,z in [(-.065,1.924),(-.039,1.942),(.12,1.954),(.335,1.961),(.351,1.946),(.316,1.928),(.119,1.926),(-.051,1.91)]])
o=loft('Bimini',rows,blue)
o.data.materials.append(mats[white]);o.data.materials.append(mats[red])
for f in o.data.polygons:
 if f.index//8 in [4,7,24,27]:f.material_index=1
 if f.index//8 in [5,6,25,26]:f.material_index=2
# off-road safety flag
group='Beach pennant'
def whip(t):return V((-.63-.09*t, .783+.334*t+.155*t*t,1.254+1.077*t))
tube('Flexible whip',[whip(i/15) for i in range(16)],.01,bar,9)
cyl('Whip mount',whip(.027),.046,.136,steel,whip(.1)-whip(0))
for i in range(6):cyl('Whip spring',whip(.071+i*.013),.027,.009,dark,whip(.1)-whip(0))
ball('Safety cap',whip(1),(.022,.022,.022),red,10,5)
vs=[];fs=[];uvs=[]
for i in range(33):
 u=i/32
 for k in range(9):
  v=k/8
  p=whip(.716+.268*v)+V(( .184*u+.054*sin(10*u+v)*u,.471*u,.061*u+.021*sin(7*u)*u))
  p.y-=.085*(1-abs(v-.5)*2)*u**4
  vs.append(p);uvs.append((u,v))
  if k*i:fs.append((i*9+k-10,i*9+k-1,i*9+k,i*9+k-9))
o=mesh('Spindrift pennant',vs,fs,flag,True,False)
ly=o.data.uv_layers.new(name='UVMap')
for l in o.data.loops:ly.data[l.index].uv=uvs[l.vertex_index]
for v in [.721,.974]:ring('Flag eyelet',whip(v),whip(.99)-whip(.93),.015,.007,steel,10,5)
# Final hardware
group='Transom'
for j in [-1,1]:
 p=V((j*.537,1.628,.741));a=V((j*.164,.944,.288)).normalized();u,v,a=basis(a)
 ring('Inset heat collar',p+a*.123,a,.092,.006,dark,32,6)
 for k in range(12):
  t=tau*k/12;r=u*cos(t)+v*sin(t)
  cyl('Exhaust rivet',p+a*.146+r*.134,.007,.005,ink,r,8)
 # sleeve and interior fluting
 lathe('Black lining',p,a,[(.096,.096),(.142,.098),(.156,.102),(.154,.094),(.136,.088),(.09,.09)],dark,32,True)
 for k in range(14):
  t=tau*k/14;r=u*cos(t)+v*sin(t)
  rod('Baffle port',p+a*.105+r*.089,p+a*.156+r*.096,.006,ink,6)
 for k in [-1,1]:
  x=j*(.632+k*.101);r=.076 if k<0 else .068
  for f in [-1,1]:
   cyl('Tail bolt',(x+f*.084,1.638,1.144),.009,.026,steel,Y,6)
  for i in [-1,0,1]:
   rod('Prism',(x+i*.012,1.7005,1.064),(x+i*.012,1.7005,1.10),.003,stop if k<0 else amber,6)
 # routing of leads
 tube('Feed line',[(j*.192,1.513,1.241),(j*.317,1.537,1.242),(j*.364,1.55,1.109),(j*.286,1.592,.961),(j*.327,1.573,.886)],.014,bar,9,.055)
 for x,z in [(.356,1.143),(.312,1.011)]:
  cyl('Union',(j*x,1.566,z),.022,.038,gold,(j*.4,-.09,1),8)
 # aluminum adjuster
 for k in [-1,1]:
  hexnut((j*(.469+k*.035),1.401,1.365),Z,.011)
group='Front clip'
for j in [-1,1]:
 p=V((j*.493,-1.601,.953));a=V((.122*j,-1,.097)).normalized();u,v,a=basis(a)
 for t in range(6):
  e=t*pi/3
  hexnut(p+a*.056+.159*(u*cos(e)+v*sin(e)),a,.009,steel)
 # fine grille inner highlight
 for i in range(3):
  rod('Lens fluting',p+a*.106+v*(i-1)*.022-u*.043,p+a*.106+v*(i-1)*.022+u*.043,.003,day,6)
 for i in [0,1]:
  rod('Indicator rib',(j*.771-.036,-1.606,.927+i*.019),(j*.771+.036,-1.606,.927+i*.019),.004,amber,6)
 # mirror split
 box('Wing repeater',(j*.795,-.481,1.428),(.134,.018,.023),amber,.009,(0,0,j*.23),3)
 # strengthen steering arm mount
 rod('Track brace',(j*.426,-1.116,.382),(j*.667,-1.146,.401),.029,bar)
 # bumper protection
 rod('End bung',(j*.63,-1.573,.581),(j*.634,-1.554,.591),.059,dark,12)
# behind the seats
group='Flight deck'
for j in [-1,1]:
 x=j*.296
 # piping around the headrest upholstery 
 pts=[(x+u,.305+.128*v,1.523+v) for u,v in [(-.157,-.05),(-.157,.066),(-.129,.107),(-.105,.116),(.105,.116),(.129,.107),(.157,.066),(.157,-.05)]]
 tube('Piping',pts,.008,blue,7,.023)
 box('Shell pad',(x,.475,1.487),(.241,.042,.134),bar,.02,(-.143,0,0),3)
 for i in [-1,0,1]:
  box('Shell vent',(x,.498+i*.0032,1.487+.029*i),(.173-.022*abs(i),.011,.012),ink,.004,(-.143,0,0),2)
exec(open('finish.py').read())
