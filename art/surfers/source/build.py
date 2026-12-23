import bpy,os,sys,math,random
from mathutils import Vector as V,Matrix,Euler
from math import *
base=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(base)
random.seed(37)
B=int(os.getenv('BIG',0)); N='tower-breaker' if B else 'surfer'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.unit_settings.system='METRIC'
mats={}
import json
palette={}
def rgb(c):return tuple(((v/255+.055)/1.055)**2.4 for v in bytes.fromhex(c))+(1,)
def mat(name,c,rough=.5,tex=None,metal=0,bump=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;m.diffuse_color=rgb(c)
 t=m.node_tree;n=t.nodes.get('Principled BSDF')
 n.inputs[0].default_value=rgb(c);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
 if tex:
  im=bpy.data.images.load(base+'/source/maps/'+tex+'.png');im.pack()
  q=t.nodes.new('ShaderNodeTexImage');q.image=im;q.location=(-540,250);t.links.new(q.outputs[0],n.inputs[0])
 if bump:
  q=t.nodes.new('ShaderNodeTexNoise');q.location=(-560,-260);q.inputs['Scale'].default_value=320 if bump==1 else 550;q.inputs['Detail'].default_value=3
  a=t.nodes.new('ShaderNodeBump');a.location=(-275,-200);a.inputs['Distance'].default_value=.00065;a.inputs['Strength'].default_value=.19*bump;t.links.new(q.outputs[0],a.inputs['Height']);t.links.new(a.outputs[0],n.inputs['Normal'])
  z=t.nodes.new('ShaderNodeTexCoord');z.location=(-840,-250);t.links.new(z.outputs['Object'],q.inputs[0])
 palette[name]=(tex,c,rough,metal)
 mats[name]=m;return name
skin=mat('Salt tan','be5c38' if B else 'fda35e',.49,'skin'+str(B),bump=1)
pink=mat('Sunburn','ad432e' if B else 'f58052',.44,bump=1)
face=mat('Freckles','f69559',.52,'face'+str(B),bump=1)
hair=mat('Sunlit locks','321b27' if B else 'febe20',.36,'black' if B else 'gold',bump=1)
root=mat('Roots','241321' if B else 'e88311',.43)
streak=mat('Sun gloss','653142' if B else 'ffe67a',.38)
dark=mat('Lashes','28111a',.52)
brow=mat('Brow','221325' if B else '7c3113')
white=mat('Porcelain','fff8e9',.28)
eye=mat('Lagoon iris','0c787b',.23,'eye')
navy=mat('Neoprene','10223a',.63,bump=2)
tire=mat('Rubber','232537',.54,bump=1)
aqua=mat('Aqua','00b5ba',.42,bump=1)
red=mat('Tangerine','ff4122',.54,bump=2)
sun=mat('Pollen','ffb513',.44)
cream=mat('Canvas','ffebbe',.6,bump=2)
metal=mat('Brass','ffbf44',.29,metal=.64)
short=mat('Aloha','036c7b',.68,'short'+str(B),bump=2)
band=mat('Racing stripes','da2211',.58,'band',bump=2)
if B:ink=mat('High tide','bd5a33',.52,'tatau',bump=1);jersey=mat('Breaker club','f44d14',.65,'jersey',bump=2)
else:deck=mat('Riptide • wax','ffa315',.31,'deck',bump=1)
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
bones={};parts=[];verts=[];faces=[];uvs=[];ids=[];weights=[];bone='head'
def bn(n,p,q,parent=None):bones[n]=(V(p),V(q),parent);return n
def mix(a,b,r):return {a:1-r,b:r}
def mesh(name):
 global verts,faces,uvs,ids,weights
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
 ml=list(dict.fromkeys(ids))
 for m in ml:me.materials.append(mats[m])
 me.polygons.foreach_set('material_index',[ml.index(m) for m in ids]);me.polygons.foreach_set('use_smooth',[True]*len(ids))
 uv=me.uv_layers.new(name='Surf');uv.data.foreach_set('uv',[a for u in uvs for p in u for a in p])
 groups={}
 for i,w in enumerate(weights):
  for k,v in (w if isinstance(w,dict) else {w:1}).items():
   if v<=0:continue
   if k not in groups:groups[k]=o.vertex_groups.new(name=k)
   groups[k].add([i],v,'REPLACE')
 print(name,'triangles',sum(len(f)-2 for f in faces),flush=True);parts.append(o)
 verts=[];faces=[];uvs=[];ids=[];weights=[]
 return o
def vtx(p,w=None):verts.append(V(p));weights.append(w or bone);return len(verts)-1
def f(inds,m,uv=None,flip=False):
 faces.append(inds[::-1] if flip else inds);ids.append(m)
 if uv is None:uv=[(.5,.5)]*len(inds)
 uvs.append(uv[::-1] if flip else uv)
def powr(x,k):return copysign(abs(x)**k,x)
def loft(rows,m,n=12,cap=True,power=1,vs=None,ws=None,uvfun=None):
 # center, horizontal radius vector, depth vector
 rings=[];vs=vs if vs is not None else [i/(len(rows)-1) for i in range(len(rows))]
 for i,(c,u,v) in enumerate(rows):
  k=power[i] if isinstance(power,list) else power
  ring=[vtx(V(c)+V(u)*powr(sin(j*tau/n-pi),k)-V(v)*powr(cos(j*tau/n-pi),k),ws[i] if ws else None) for j in range(n)] if V(u).length>.00001 else [vtx(c,ws[i] if ws else None)]
  rings.append(ring)
 def at(i,j):
  ix=rings[i][j%len(rings[i])]
  return ix,(uvfun(verts[ix]) if uvfun else (j/n,vs[i]))
 for i in range(len(rows)-1):
  for j in range(n):
   q=[at(i,j),at(i,j+1),at(i+1,j+1),at(i+1,j)];q=list(dict(q).items());f([a for a,b in q],m[i] if type(m)==list else m,[b for a,b in q])
 if cap:
  for i in [0,-1]:
   if len(rings[i])>1:f(rings[i],m[i] if type(m)==list else m,flip=i==0)
def body(rows,m,n=12,k=1,w=None,vs=None):
 loft([((x,y,z),X*a,Y*b) for z,a,b,y,x in [tuple(r)+(0,)*(5-len(r)) for r in rows]],m,n,power=k,ws=w,vs=vs)
def ball(c,r,m,n=10,l=6,rot=None,k=1):
 if type(r) in (int,float):r=(r,)*3
 R=Euler(rot).to_matrix() if type(rot)==tuple else rot if rot is not None else Matrix.Identity(3)
 a,b,h=[R.col[i]*v for i,v in enumerate(r)]
 rows=[]
 for i in range(l+1):
  t=i*pi/l-pi/2;j=powr(max(cos(t),0),k);rows.append((V(c)+h*powr(sin(t),k),a*j,b*j))
 loft(rows,m,n,power=k)
def tube(path,r,m,n=8,axis=None,k=1,w=None,vs=None):
 pts=list(map(V,path));rows=[]
 if type(r) in (float,int):r=[r]*len(pts)
 for i,(p,a) in enumerate(zip(pts,r)):
  d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  if i==0:u=V(axis) if axis is not None else (X if abs(d.x)<.85 else Y)
  v=d.cross(u).normalized();u=v.cross(d).normalized()
  a,b=a if type(a)==tuple else (a,a)
  rows.append((p,a*u,b*v))
 loft(rows,m,n,power=k,ws=w,vs=vs)
def span(a,b,r,m,n=10,**kw):
 tube([V(a).lerp(V(b),t) for t,v in r],[v for t,v in r],m,n,**kw)
def trim(a,b,r,h,m,n=12,k=1):
 d=(V(b)-V(a)).normalized();p=V(a)
 span(p-d*h/2,p+d*h/2,[(0,r*.93),(.18,r),(.82,r),(1,r*.93)],m,n,k=k)
def ovalband(z,x,y,h,m,cy=0,n=16,k=1):
 body([(z+u*h,x*a,y*a,cy) for u,a in [(-.5,.97),(-.35,1),(.35,1),(.5,.97)]],m,n,k)
def smoothpath(pts,widths):
 points=[];r=[]
 for i in range(len(pts)-1):
  a,b,c,d=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,len(pts)-1)]
  points.extend([b,b*.5625+c*.5625-a*.0625-d*.0625]);r.extend([widths[i],(widths[i]+widths[i+1])*.5])
 return points+[pts[-1]],r+[widths[-1]]
def head():
 global bone
 bone='head'
 if B:
  a=.457;cy=-.27;z=1.697;h=.859;k=.78
  prof=[(0,.49,.52,-.055),(.04,.73,.75,-.055),(.135,.94,.96,-.033),(.25,1,1,-.012),(.39,1,1,0),(.49,.96,.97,0),(.63,.95,.97,0),(.8,.965,.98,0),(.93,.8,.85,0),(1,.44,.6,0)]
 else:
  a=.277;cy=-.095;z=1.235;h=.535;k=.94
  prof=[(0,.34,.51,-.034),(.055,.59,.76,-.03),(.155,.81,.915,-.017),(.276,.965,.99,-.006),(.4,1,1,0),(.52,.99,.99,0),(.68,.98,.98,0),(.8,.965,.977,0),(.94,.75,.8,0),(1,.38,.48,0)]
 body([(z+h*t,a*rx,a*.88*ry,cy+dy) for t,rx,ry,dy in prof],face,32 if B else 24,k,vs=[p[0] for p in prof])
 # relative face coordinates
 def p(x,y,v):return V((a*x,cy+a*y,z+h*v))
 def rad(x,y,v):return (a*x,a*y,a*v)
 for s in [-1,1]:
  ball(p(.98*s,-.015,.424),rad(.212,.145,.274),skin,12,7,(0,.23*s,0))
  ball(p(1.036*s,-.135,.426),rad(.116,.045,.153),pink,9,5,(0,.26*s,0))
  if s<0 or B:
   ball(p(s*1.047,-.14,.328),a*.062,metal,8,5)
  xx=.368 if B else .379; yy=-.776 if B else -.791;zz=.543 if B else .552
  c=p(s*xx,yy,zz+(.019 if s<0 and not B else 0));r=a*(.274 if B else .301);dep=a*.139;rz=a*(.252 if B else (.36 if s<0 else .322))
  R=Matrix.Rotation((.20 if B else .31)*s,3,'Z')
  ts=[-.34+3.822*i/12 for i in range(13)]
  tube([c+R@V((r*.935*cos(t),-dep*.357,rz*.938*sin(t))) for t in ts],[a*(.002+.043*sin(pi*i/12)**.62) for i in range(13)],dark,6)
  ball(c,(r,dep,rz),white,16,9,R)
  ir=a*(.154 if B else .181)
  def pt(x,v):
   return c+R@V((x-s*.049*a,-dep*sqrt(max(0,1-((x-s*.049*a)/r)**2-((v+.006)/rz)**2))-.003,v+.006))
  rings=[]
  for t in [0,.62,1,1.076]:
   ring=[]
   for i in range(16):
    u=cos(tau*i/16)*t;v=sin(tau*i/16)*t;ring.append((vtx(pt(ir*u,ir*1.08*v)),(.5+.49*u,.5+.49*v)))
   rings.append(ring)
  for j in range(3):
   for i in range(16):
    l=(i+1)%16;q=[rings[j][i],rings[j+1][i],rings[j+1][l],rings[j][l]]
    if not j:q.pop()
    f([v[0] for v in q],eye if j<2 else dark,[v[1] for v in q])
  if B:
   path=[(.025,-.94,.588),(.129,-.968,.599),(.368,-.963,.651),(.565,-.892,.701),(.76,-.747,.713),(.872,-.605,.677)]
  elif s<0:path=[(.074,-.951,.717),(.199,-.976,.79),(.437,-.916,.819),(.588,-.807,.812),(.788,-.633,.735)]
  else:path=[(.073,-.95,.664),(.224,-.965,.709),(.41,-.931,.729),(.596,-.793,.726),(.767,-.632,.692)]
  tube([p(x*s,y,v) for x,y,v in path],[a*r for r in ([.049,.114,.127,.102,.072,.012] if B else [.028,.072,.07,.046,.008])],brow,9,axis=Z)
 # nose & zinc
 ball(p(0,-.906,.426),rad(.256 if B else .191,.198,.152),pink,16,9)
 for s in [-1,1]:
  ball(p(s*.128,-1.039,.387),rad(.055,.022,.031),brow,8,4,(0,.15*s,0))
 tube([p(x,-1.071+.065*(abs(x)/.18)**2,.463+.01*cos(x*18)) for x in [-.175,-.132,-.075,0,.075,.137,.18]],[a*r for r in [.006,.041,.045,.049,.045,.035,.006]],cream,7)
 if B:
  for s in [-1,1]:
   tube([p(x*s,y,v) for x,y,v in [(.012,-.963,.413),(.115,-1.007,.411),(.294,-1.02,.407),(.482,-.984,.408),(.671,-.91,.391),(.776,-.841,.427),(.834,-.766,.479)]],[a*r for r in [.046,.125,.139,.107,.073,.046,.004]],root,12,axis=Z)
   tube([p(x*s,y,v) for x,y,v in [(.135,-1.124,.427),(.297,-1.155,.434),(.456,-1.086,.435),(.6,-1.021,.429)]],[a*r for r in [.001,.019,.014,.001]],hair,6)
   tube([p(x*s,y,v) for x,y,v in [(.76,-.65,.718),(.835,-.577,.587),(.91,-.426,.447),(.88,-.48,.36)]],[.073,.074,.052,.009],root,10)
  ball(p(0,-.969,.068),rad(.242,.097,.114),root,14,8)
  for i in range(-2,3):
   tube([p(.085*i,-.928,.14-.017*abs(i)),p(.078*i,-1.003,.076-.004*abs(i)),p(.073*i,-1.02,.036+.004*abs(i)),p(.049*i,-.983,-.043+.016*abs(i))],[.021,.049,.044,.002],root,10)
 ball(p(0,.092,.71),rad(1.052,.897,.745),root,18,10)
 for j in range(-3,4):
  u=j*.251
  path=[p(u*.67,.22,1.114),p(u*.91,.721-.32*u*u,1.016),p(u,.893-.42*u*u,.728),p(u*.95,1.008-.394*u*u,.449),p(u*.82,1.089-.407*u*u,.277),p(u*.83,1.212-.395*u*u,.253+.065*sin(2*j))]
  tube(path,[a*r for r in [.153,.205,.172,.221,.154,.003]],hair,9 if B else 7,axis=X)

 for s in [-1,1]:
  for i in range(3):
   x=.92-i*.225
   tube([p(s*x,.035+.24*i,.661),p(s*(x+.062),.214+.246*i,.414),p(s*(x+.126),.243+.254*i,.282),p(s*(x+.25),.247+.28*i,.246+.014*i)],[a*t for t in [.17,.242,.158,.004]],hair,8)
 if B:
  ovalband(z+h*.793,a*1.055,a*1.126,.155,band,cy+.053,28,.82)
  # swept pompadour
  for i in range(-3,4):
   t=i*.257
   path=[p(t*.84,-.614,.874),p(t,-.771,.938),p(t*1.04,-.668,1.082-.068*t*t),p(t,-.396,1.154-.105*t*t),p(t*.91,.008,1.125-.09*t*t),p(t*.739,.54,.973),p(t*.61,.86,.923)]
   path=[v+V((-.042*sin(j*pi/6),0,.051*cos(i*.8)+.025*t)) for j,v in enumerate(path)]
   path,w=smoothpath(path,[a*r for r in [.115,.24,.258,.272,.275,.18,.009]])
   tube(path,w,hair,13,axis=X)
  path,w=smoothpath([p(*v) for v in [(.39,-.871,1.1),(.189,-1.006,1.138),(-.114,-1.054,1.097),(-.248,-1.069,.993),(-.209,-1.079,.896),(-.062,-1.078,.856),(.044,-1.069,.89),(.073,-1.066,.934)]],[a*v for v in [.14,.184,.171,.13,.102,.063,.034,.002]])
  tube(path,w,hair,12,axis=Y)
  for s in [-1,1]:
   ball(p(s*.926,-.228,.921),rad(.194,.47,.274),root,12,7)
 else:
  ovalband(z+h*.794,a*1.05,a*1.1,.075,aqua,cy+.031,24)
  ovalband(z+h*.825,a*1.053,a*1.103,.012,cream,cy+.031,24)
  # windswept curling fringe
  def lock(q,widths,glint=True):
   pts=[p(*v) for v in q]
   if glint:pts,widths=smoothpath(pts,widths)
   tube(pts,[a*t for t in widths],hair,9,axis=Y)
   if glint:
    t=[v-Y*a*r*.944+Z*a*r*.15 for v,r in zip(pts,widths)]
    tube(t,[a*r for r in [.004]+[.026]*(len(t)-2)+[.001]],streak,5)
  lock([(.79,-.47,.88),(.555,-.675,1.016),(.249,-.725,1.071),(-.138,-.718,1.062),(-.583,-.63,1.035),(-.927,-.572,1.102),(-1.162,-.608,1.206)],[.13,.35,.406,.381,.274,.14,.002])
  lock([(.656,-.71,.927),(.41,-.905,.966),(.205,-.985,.956),(-.071,-1.008,.91),(-.293,-.979,.898),(-.498,-.94,.946)],[.127,.171,.192,.129,.07,.002])
  lock([(.573,-.24,.962),(.314,-.278,1.155),(-.095,-.24,1.218),(-.487,-.285,1.24),(-.751,-.312,1.357)],[.26,.318,.267,.145,.002])
  for s in [-1,1]:
   lock([(.577*s,-.451,.99),(.862*s,-.554,.943),(1.028*s,-.472,.816),(1.181*s,-.417,.776),(1.288*s,-.408,.822)],[.166,.229,.171,.087,.002],False)
   lock([(.823*s,-.431,.805),(.942*s,-.39,.659),(.884*s,-.445,.493)],[.091,.131,.007],False)
   lock([(.318*s,.12,1.126),(.606*s,.208,1.075),(.88*s,.314,.971),(1.152*s,.438,1.009)],[.27,.314,.253,.004],False)
def torso():
 global bone
 pelvis=bn('pelvis',(0,0,.84 if B else .688),(0,0,1.055 if B else .835),'root')
 spine=bn('spine',bones[pelvis][1],(0,-.032,1.46 if B else 1.039),pelvis)
 chest=bn('chest',bones[spine][1],(0,-.082,1.937 if B else 1.245),spine)
 neck=bn('neck',bones[chest][1],(0,-.204,2.03) if B else (0,-.09,1.313),chest)
 bn('head',bones[neck][1],(0,-.25,2.559) if B else (0,-.095,1.77),neck)
 bone=chest
 if B:
  body([(1.72,.32,.303,-.12),(2,.336,.32,-.164),(2.18,.25,.21,-.156)],skin,16,w=[chest,neck,neck])
  body([(.958,.355,.266), (1.002,.388,.311),(1.12,.402,.318), (1.298,.454,.354,-.015),(1.489,.583,.412,-.056),(1.648,.703,.46,-.09),(1.807,.749,.466,-.09),(1.937,.695,.413,-.066),(2.014,.49,.339,-.051),(2.064,.31,.26,-.079)],jersey,32,.86,[pelvis,mix(pelvis,spine,.4),spine,spine,mix(spine,chest,.6),chest,chest,chest,chest,chest],[0,.09,.19,.31,.46,.578,.69,.8,.91,1])
  for s in [-1,1]:
   tube([(s*x,y,z) for x,y,z in [(.541,.186,1.65),(.586,.246,1.82),(.512,.174,1.99),(.501,-.067,2.056),(.52,-.273,1.994),(.552,-.405,1.85),(.621,-.363,1.709),(.58,-.22,1.617)]],.04,navy,9)
  ovalband(1.965,.365,.34,.077,navy,-.117,20)
 else:
  body([(1.139,.132,.119,-.063),(1.257,.106,.107,-.065),(1.387,.112,.12,-.088)],skin,12,w=[chest,neck,neck])
  body([(.73,.17,.136),(.85,.144,.117),(.927,.152,.12,-.011),(1.004,.143,.121,-.021),(1.12,.19,.149,-.038),(1.193,.211,.144,-.047),(1.236,.174,.126,-.049),(1.266,.091,.081,-.06)],skin,14,.92,[pelvis,spine,spine,mix(spine,chest,.32),chest,chest,chest,chest])
  ball((0,-.131,.927),(.012,.003,.008),pink,7,4)
  q=[((.138+.045*max(0,cos(t)))*sin(t),-.075-.135*cos(t)-.052*sin(t)**2*max(0,cos(t))**.3,1.28-.166*max(0,cos(t))**1.62) for t in [tau*i/20 for i in range(21)]]
  tube(q,.009,brow,5)
  for i in list(range(1,5))+list(range(16,20)):
   ball(q[i],(.022,.015,.017),cream if i%3 else aqua,6,4)
  tube([(0,-.211,1.137),(0,-.218,1.106),(.018,-.218,1.067),(.012,-.211,1.043)],[.017,.029,.014,.001],cream,7)
 bone=pelvis
 if B:
  body([(.703,.258,.227),(.819,.455,.334),(.953,.426,.34),(1.039,.399,.286)],short,20,vs=[.23,.43,.618,.85])
  ovalband(1.003,.461,.365,.123,navy,0,20)
  ovalband(.986,.464,.368,.028,sun,0,20)
  ball((0,-.36,.999),(.106,.035,.065),metal,12,7,k=.52)
  ball((0,-.374,.999),(.084,.028,.049),tire,12,7,k=.51)
  for i in [-1,1]:ball((i*.055,-.403,.999),.014,metal,8,5)
  for i in [-1,1]:
   for j in range(5):
    t=i*(.394+j*.189)
    ball((.463*sin(t),-.365*cos(t),1.039),(.026,.014,.005),cream,6,4,(0,0,t))
 else:
  body([(.622,.155,.116),(.691,.205,.15),(.776,.186,.147),(.818,.166,.133)],short,14,vs=[.3,.5,.75,.84])
  ovalband(.802,.188,.151,.067,red)
  ovalband(.826,.185,.151,.013,cream)
  for s in [-1,1]:
   tube([(s*x,y,z) for x,y,z in [(0,-.154,.801),(.033,-.168,.829),(.054,-.176,.814),(.042,-.179,.798),(.004,-.173,.8),(.019,-.178,.755),(.026,-.172,.724 if s==1 else .739)]],.0065,cream,5)
  ball((0,-.17,.801),.015,cream,7,4)
def legs(s):
 global bone
 t='.L' if s==1 else '.R'
 a=V((s*.237,0,.854) if B else (s*.102,0,.73));b=V((s*.407,-.14,.489) if B else (s*.156,-.074,.413));c=V((s*.502,.035,.168) if B else (s*.202,.024,.117))
 thigh=bn('thigh'+t,a,b,'pelvis');shin=bn('calf'+t,b,c,thigh);foot=bn('foot'+t,c,c+V((s*.055,-.277,-.044)),shin)
 bone=thigh
 if B:
  tube([a,a.lerp(b,.25),a.lerp(b,.75),b,b.lerp(c,.29),b.lerp(c,.5),b.lerp(c,.9),c],[.188,.224,.176,.175,.17,.162,.122,.122],skin,16,w=[thigh]*3+[mix(thigh,shin,.54)]+[shin]*4)
  span(a,b,[(-.305,.158),(-.088,.216),(.21,.26),(.548,.249),(.796,.263),(.856,.243)],short,20,w=[mix('pelvis',thigh,.14),mix('pelvis',thigh,.44),thigh,thigh,thigh,thigh],vs=[1,.84,.65,.34,.016,0])
  bone=shin;trim(b.lerp(c,.65),c,.157,.162,navy,14);trim(b.lerp(c,.56),c,.163,.042,red,14)
 else:
  tube([a,a.lerp(b,.6),a.lerp(b,.83),b,b.lerp(c,.28),b.lerp(c,.51),b.lerp(c,.884),c],[.093,.083,.077,.078,.074,.067,.05,.052],skin,10,w=[thigh]*3+[mix(thigh,shin,.49)]+[shin]*4)
  span(a,b,[(-.198,.083),(.013,.113),(.319,.116),(.656,.117),(.789,.124),(.833,.114)],short,12,k=.91,w=[mix('pelvis',thigh,.23),mix('pelvis',thigh,.54),thigh,thigh,thigh,thigh],vs=[1,.85,.65,.29,.014,0])
  bone=shin;trim(c.lerp(b,.257),b,.069,.052,navy,10);trim(c.lerp(b,.269),b,.071,.016,aqua,10)
 bone=foot
 scale=1.59 if B else 1
 R=Matrix.Rotation(.21*s,3,'Z')
 def pt(x,y,z):return V((c.x,c.y,0))+scale*(R@V((s*x,y,z)))
 def sole(prof,m):
  loft([(pt(0,-.078,z),R@X*(x*scale),R@Y*(y*scale)) for z,x,y in prof],m,16 if B else 12,power=.76)
 sole([(0,.102,.186),(.014,.12,.201),(.035,.121,.201),(.052,.114,.19)],navy)
 sole([(.032,.122,.2),(.046,.121,.2),(.052,.114,.193)],sun if B else aqua)
 ball(pt(0,-.057,.097),V((.097,.153,.068))*scale,skin,12,6,R,.83)
 for i in range(4):
  ball(pt(-.067+i*.051,-.221+i*.012,.081),V((.036-i*.003,.062-i*.007,.041-i*.004))*scale,skin,8,5,R)
 if B:
  for x in [-.061,0,.061]:ball(pt(x,-.141,.177-.023*abs(x)/.061),V((.013,.026,.008))*scale,sun,8,5,R)
  for i in range(5):
   y=-.19+i*.023
   tube([pt(x,y,z) for x,z in [(-.103,.046),(-.099,.105),(-.061,.146),(0,.16),(.065,.147),(.099,.105),(.103,.046)]],.015*scale,red if i in [0,4] else navy,7)
 else:
  for side in [-1,1]:
   tube([pt(0,-.21,.095),pt(0,-.183,.137),pt(.059*side,-.121,.149),pt(.093*side,-.089,.109),pt(.106*side,-.057,.043)],.014,red,6)
  ball(pt(0,-.178,.145),.02,sun,7,4)
def arms(s):
 global bone
 t='.L' if s==1 else '.R'
 if B:a,b,c=map(V,[(s*.679,-.042,1.786),(s*.995,-.073,1.313),(s*1.032,-.526,1.023)])
 elif s<0:a,b,c=map(V,[(-.196,-.048,1.16),(-.366,-.125,.887),(-.469,-.351,1.126)])
 else:a,b,c=map(V,[(.196,-.048,1.16),(.316,.037,.861),(.361,-.247,.932)])
 collar=bn('clavicle'+t,(0,-.065,a.z+.03),a,'chest');upper=bn('upperarm'+t,a,b,collar);lower=bn('forearm'+t,b,c,upper);hand=bn('hand'+t,c,c+(V((0,-.218,-.121)) if B else V((.032,-.065,.075)) if s>0 else V((0,-.051,.139))),lower)
 bone=upper
 if B:
  tube([a.lerp(b,-.512),a.lerp(b,-.41),a.lerp(b,-.2),a,a.lerp(b,.25),a.lerp(b,.49),a.lerp(b,.72),b,b.lerp(c,.265),b.lerp(c,.53),b.lerp(c,.91),c],[.063,.234,.31,.342,.327,.293,.276,.216,.257,.265,.214,.183],ink if s==1 else skin,20,vs=[1,.94,.81,.69,.545,.42,.31,.249,.172,.103,.021,0],w=[mix(collar,upper,.38),mix(collar,upper,.55),mix(collar,upper,.83)]+[upper]*4+[mix(upper,lower,.5)]+[lower]*4)

  bone=lower;d=(c-b).normalized()
  # chunky impact guards
  span(b,c,[(.182,.247),(.245,.298),(.344,.316),(.858,.319),(.935,.283),(.964,.235)],navy,20)
  for j in [.287,.831]:trim(b.lerp(c,j),c,.329,.066,sun,20)
  for i in range(12):
   u=V((cos(i*pi/6),0,0));u=(X-d*d.dot(X)).normalized();v=d.cross(u);n=u*cos(i*pi/6)+v*sin(i*pi/6)
   R=Matrix((n,d.cross(n),d)).transposed()
   p0=b.lerp(c,.56)+n*.315
   ball(p0,(.038,.071,.114),tire,8,6,R,.48)
   if i%2==1:ball(p0+n*.037,(.017,.029,.029),metal,8,5,R)
  bone=hand
  palm=c+V((.006*s,-.19,-.119))
  ball(palm,(.268,.267,.254),skin,20,12,(.22,.18*s,0),.74)
  # curled fingers
  for i in range(4):
   x=s*(i-1.5)*.119
   p0=palm+V((x,-.188+.017*abs(i-1.4),-.028-.025*i))
   R=Euler((.31,.109*s,.021*s)).to_matrix()
   ball(p0,(.086,.121,.168-.012*i),skin,12,8,R,.76)
   ball(p0+V((0,.087,-.102)),(.076,.115,.083),skin,10,7,R)
  tube([palm+V((s*x,y,z)) for x,y,z in [(-.16,.036,.052),(-.241,-.062,.049),(-.26,-.154,.049),(-.218,-.224,.061),(-.163,-.25,.065),(-.114,-.258,.064)]],[.12,.107,.095,.097,.077,.018],skin,14)
  ball(palm+V((-.186*s,-.309,.081)),(.052,.019,.044),pink,10,6,(0,0,-s*.29))
 else:
  tube([a.lerp(b,-.234),a.lerp(b,-.15),a,a.lerp(b,.27),a.lerp(b,.649),b,b.lerp(c,.282),b.lerp(c,.594),b.lerp(c,.861),c],[.025,.072,.093,.086,.07,.061,.079,.068,.049,.05],skin,11,w=[mix(collar,upper,.33),mix(collar,upper,.63)]+[upper]*3+[mix(upper,lower,.53)]+[lower]*4)
  bone=lower
  trim(b.lerp(c,.834),c,.063,.064,navy if s<0 else aqua,10)
  trim(b.lerp(c,.811),c,.065,.019,sun if s<0 else cream,10)
  bone=hand
  if s<0:
   ball((-.49,-.401,1.19),(.093,.063,.104),skin,12,7,(.15,.18,0),.82)
   for j in range(3):
    x=-.543+j*.052;z=1.225+.012*sin(j*1.85)
    tube([(x,-.402,z-.016),(x,-.431,z+.038),(x,-.47,z+.026),(x,-.486,z-.016),(x,-.478,z-.041),(x,-.471,z-.048)],[.03,.033,.031,.029,.02,.009],skin,8)
   for path in [[(-.532,-.398,1.189),(-.581,-.415,1.25),(-.605,-.411,1.309),(-.621,-.398,1.349),(-.626,-.399,1.36)],[(-.442,-.413,1.164),(-.398,-.444,1.185),(-.367,-.445,1.226),(-.344,-.444,1.271),(-.344,-.443,1.287)]]:
    tube(path,[.041,.035,.03,.025,.006],skin,9)
  else:
   ball((.377,-.304,.959),(.074,.069,.092),skin,10,7)
   for j in range(4):
    z=.901+j*.041;x=.39+.009*j
    tube([(x-.04,-.326,z),(x,-.369,z),(x+.046,-.37,z),(x+.068,-.352,z),(x+.073,-.334,z)],[.025,.024,.023,.022,.009],skin,8)
   tube([(.334,-.325,1),(.353,-.335,1.045),(.4,-.316,1.062),(.424,-.303,1.06)],[.037,.032,.028,.009],skin,8)
def board():
 global bone
 bone='hand.L'
 ctr=V((.634,-.271,1.074));R=Matrix.Rotation(.178,3,'Y')
 def pt(x,y,z):return ctr+R@V((x,y,z))
 # rockered foil 
 rows=[]
 for z,w in [(-.9,.094),(-.887,.137),(-.792,.18),(-.558,.23),(-.35,.262),(-.126,.279),(.078,.279),(.322,.26),(.513,.224),(.678,.171),(.816,.106),(.91,.036),(.927,.008)]:
  y=.061*(abs(z)/.93)**3;h=.041-.021*(abs(z)/.93)**2
  rows.append((pt(0,y,z),R@X*w,Y*h))
 def tex(v):
  u=R.transposed()@(v-ctr)
  return (.5+u.x/.57,(u.z+.905)/1.84)
 start=len(faces)
 loft(rows,deck,16,power=.667,uvfun=tex)
 for j in range(start,start+16*(len(rows)-1)):
  if (j-start)%16 in [0,1,2,3,12,13,14,15]:uvs[j]=[(1-u,v) for u,v in uvs[j]]
 for s in [-1,1]:
  tube([c+s*u for c,u,v in rows],[.004]+[.009]*11+[.003],cream,6)
 for x in [-.085,0,.085]:
  z=-.765+abs(x)
  tube([pt(x,.035,z),pt(x,.09,z-.01),pt(x,.175,z-.042),pt(x,.199,z-.083)],[(.093,.014),(.077,.013),(.038,.01),(.006,.003)],navy,7,axis=Z)
 mesh('Riptide | 6 ft')
def rig():
 global arm
 data=bpy.data.armatures.new('Coast • skeleton');arm=bpy.data.objects.new(N,data);sc.collection.objects.link(arm)
 bpy.context.view_layer.objects.active=arm;arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for name,(p,q,parent) in bones.items():
  b=data.edit_bones.new(name);b.head=p;b.tail=q
  if parent:
   b.parent=data.edit_bones[parent];b.use_connect=(b.parent.tail-p).length<.00001
 bpy.ops.object.mode_set(mode='OBJECT')
 for o in parts:
  mod=o.modifiers.new('Deform','ARMATURE');mod.object=arm;o.parent=arm
 data.display_type='STICK';arm.show_in_front=False
def build():
 bn('root',(0,0,0),(0,0,.246));torso()
 for s in [-1,1]:legs(s);arms(s)
 print('body tris',sum(len(f)-2 for f in faces))
 head();mesh('Knuckles' if B else 'Kip')
 if not B:board()
 rig()
def spin(name,x=0,y=0,z=0):
 p=arm.pose.bones[name];m=p.bone.matrix_local.to_3x3()
 p.rotation_quaternion=(m.transposed()@Euler(tuple(radians(i) for i in (x,y,z))).to_matrix()@m).to_quaternion()
def stance():
 spin('chest',5 if B else 3,0,6 if B else -5)
 spin('head',-6 if B else -2,-6 if B else 7,-5 if B else 10)
 spin('thigh.R',-20 if B else -27,0,-5);spin('calf.R',17 if B else 21)
 spin('foot.R',4)
 spin('thigh.L',14 if B else 18);spin('calf.L',4 if B else 16);spin('foot.L',8)
 if B:
  spin('upperarm.R',-9,3,1);spin('forearm.R',-24);spin('upperarm.L',12,-6,-5)
 else:spin('upperarm.R',-8,-4,2)
 bpy.context.view_layer.update()
def save():
 json.dump(palette,open(base+"/source/maps/"+N+".json","w"))
 sc.frame_set(10 if B else 8)
 arm.select_set(False)
 for area in bpy.context.screen.areas:
  if area.type=="VIEW_3D":
   sp=area.spaces.active
   sp.overlay.show_overlays=False;sp.shading.type="MATERIAL";sp.shading.studiolight_rotate_z=.65
   sp.region_3d.view_distance=4.79 if B else 3.31;sp.region_3d.view_location=(0,-.21,1.361) if B else (.088,-.12,1.008)
   sp.region_3d.view_rotation=V((-.38 if B else .361,1,-.12)).to_track_quat("-Z","Y")
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=base+'/'+N+'.blend')
def plant():
 p=arm.pose.bones['pelvis']
 bpy.context.view_layer.update()
 ob=parts[0].evaluated_get(bpy.context.evaluated_depsgraph_get())
 z=min(v.co.z for v in ob.data.vertices)
 p.location+=p.bone.matrix_local.to_3x3().transposed()@V((0,0,-z))
 bpy.context.view_layer.update()
def walk():
 sc.render.fps=24;dur=28 if B else 20;sc.frame_start=1;sc.frame_end=dur+1
 P=arm.pose.bones
 for frame in range(dur+1):
  sc.frame_set(frame+1)
  phase=tau*frame/dur;beat=cos(phase);up=sin(phase)**2
  dz=(-.076+.048*up) if B else (-.061+.044*up)
  P['pelvis'].location=P['pelvis'].bone.matrix_local.to_3x3().transposed()@V((0,0,dz))
  for side,sign in [('.R',1),('.L',-1)]:
   t=(frame/dur+(.5 if sign==-1 else 0))%1
   step=.249 if B else .213
   fwd=(1-t*4) if t<.5 else -cos(tau*(t-.5))
   lift=0 if t<.5 else sin((t-.5)*tau)
   a,b,c=[bones[x+side][0] for x in ['thigh','calf','foot']]
   r1,r2=b-a,c-b
   length=lambda d:hypot(d.y,d.z)
   l1,l2=length(r1),length(r2)
   yaw=lambda d:atan2(d.y,-d.z)
   y=-step*fwd+.015;h=(a.z+dz-c.z)-(.156 if B else .144)*lift
   r=min(l1+l2-.00001,hypot(y,h))
   u=atan2(y,h)-acos(max(-1,min(1,(r*r+l1*l1-l2*l2)/(2*r*l1))))
   v=atan2(y,h)+acos(max(-1,min(1,(r*r+l2*l2-l1*l1)/(2*r*l2))))
   spin('thigh'+side,degrees(u-yaw(r1)))
   spin('calf'+side,degrees(v-yaw(r2)-u+yaw(r1)))
   spin('foot'+side,-degrees(v-yaw(r2))+lift*(22-15*fwd))
  spin('chest',5+2*up if B else 4+1.5*up,-2*sin(phase),(-7 if B else -5)*beat)
  spin('head',-5+2*sin(2*phase) if B else -3,-4-3*sin(phase) if B else 5+3*sin(phase),5*beat)
  if B:
   spin('upperarm.R',-5+19*beat,4,3);spin('forearm.R',-14+9*beat)
   spin('upperarm.L',-5-19*beat,-4,-3);spin('forearm.L',-14-9*beat)
  else:
   spin('upperarm.R',-7+19*beat,-3,1);spin('forearm.R',-1+5*beat)
   spin('upperarm.L',-7*beat,-2,-1);spin('forearm.L',-3*beat);spin('hand.L',7*beat,1.5*sin(phase),2)
  plant()
  P['pelvis'].keyframe_insert('location',frame=frame+1)
  for p in P:
   if p.name!='root':p.keyframe_insert('rotation_quaternion',frame=frame+1)
 arm.animation_data.action.name='Breakwater | Stomp' if B else 'Riptide | Bounce'
 sc.frame_set(1)
