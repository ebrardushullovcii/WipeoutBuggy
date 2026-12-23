import bpy,os,sys,random as ran
from mathutils import Vector as V,Matrix
from functools import lru_cache
sys.path.insert(0,os.path.abspath('source'))
from roundland import *
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;data=bpy.data
s.unit_settings.system='METRIC'
s.render.engine='CYCLES';s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2
s.cycles.use_denoising=True;s.cycles.samples=12
s.render.resolution_x=1600;s.render.resolution_y=1000;s.render.resolution_percentage=100
s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=-.37
s.render.image_settings.file_format='PNG'
ran.seed(867);rand=ran.uniform;pick=ran.choice
Z=V((0,0,1));X=V((1,0,0));Y=V((0,1,0))
def polar(t):return V((cos(t),sin(t),0))
def here(a,b,h=0):return V((a,b,height(a,b)+h))
def coll(name):
 c=data.collections.new(name);s.collection.children.link(c);return c
landC=coll('01 | Meadows • terrain & lanes');sea=coll('02 | Tide & cascade');cliff=coll('03 | Columnar tuff');green=coll('04 | Palm forest');low=coll('05 | Understorey');hardware=coll('06 | Timberworks');mark=coll('07 | Race furniture');actor=coll('08 | Game scale reference');sky=coll('09 | Outer reef & weather');cams=coll('10 | Photography')
@lru_cache(None)
def rgb(q):return np.array([(v/255)**2.2 for v in bytes.fromhex(q)])
def shader(name,freq=0,rough=.64,glow=0,bump=.0):
 m=data.materials.new(name);m.use_nodes=True;nt=m.node_tree;new=nt.nodes.new;link=nt.links.new
 bs=nt.nodes['Principled BSDF'];bs.inputs['Roughness'].default_value=rough
 v=new('ShaderNodeVertexColor');v.layer_name='Dye';v.location=(-830,350);out=v.outputs[0]
 if freq:
  tc=new('ShaderNodeTexCoord');tc.location=(-1060,-40)
  for i,f in enumerate((freq,freq*16)):
   tex=new('ShaderNodeTexNoise');tex.location=(-820+280*i,-70);tex.inputs['Scale'].default_value=f;tex.inputs['Detail'].default_value=3.3;tex.inputs['Roughness'].default_value=.68
   link(tc.outputs['Object'],tex.inputs[0])
   ramp=new('ShaderNodeValToRGB');ramp.location=(-640+280*i,170)
   r=ramp.color_ramp;r.elements[0].position=.31;r.elements[1].position=.69
   r.elements[0].color=(.55 if not i else .71,)*3+(1,)
   link(tex.outputs[0],ramp.inputs[0])
   mul=new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.location=(-570+240*i,520);mul.inputs[0].default_value=1
   link(out,mul.inputs[1]);link(ramp.outputs[0],mul.inputs[2]);out=mul.outputs[0]
  if bump:
   b=new('ShaderNodeBump');b.inputs['Strength'].default_value=.32;b.inputs['Distance'].default_value=bump;b.location=(-180,-100)
   link(tex.outputs[0],b.inputs['Height']);link(b.outputs[0],bs.inputs['Normal'])
 link(out,bs.inputs[0])
 if glow:
  link(out,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=glow
 return m
soil=shader('Pigment • trail dust',.72,bump=.037)
stone=shader('Tuff • sun bleached',.43,bump=.055)
leaf=shader('Canopy • wrapped light',0,.54,.148)
paint=shader('Marine enamel',.98,.38,0,.014)
wood=shader('Salted cedar',1.5,.61,0,.024)
wet=shader('Lagoon • ripples',.24,.24,.28,.053)
spray=shader('Ice • backlit',0,.37,.53)
light=shader('Signal',0,.29,2.6)
flat=shader('Trade clouds',0,.8,.36)
kit={}
def obj(name,me,col,pos=(0,0,0),angle=0,scale=1):
 o=data.objects.new(name,me);col.objects.link(o);o.location=pos;o.rotation_euler.z=angle
 o.scale=(scale,)*3 if isinstance(scale,(float,int)) else scale
 return o
def mesh(name,v,f,cs,mat,sm=False,domain='POINT'):
 me=data.meshes.new(name);me.from_pydata(v,[],f);me.materials.append(mat)
 attr=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain=domain)
 arr=np.ones((len(cs),4),np.float32);arr[:,:3]=cs;attr.data.foreach_set('color',arr.ravel())
 if isinstance(sm,bool):
  if sm:me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 else:me.polygons.foreach_set('use_smooth',np.asarray(sm,bool))
 me.update()
 return me
def put(name,col,p,ang=0,r=1):return obj(name,kit[name],col,p,ang,r)
def dye(c):return rgb(c) if isinstance(c,str) else c
class Batch:
 def __init__(self):self.v=[];self.f=[];self.c=[];self.sm=[]
 def add(self,v,f,c,sm=False):
  k=len(self.v);self.v.extend(v);self.f.extend(tuple(i+k for i in face) for face in f);self.sm.extend([sm]*len(f))
  if isinstance(c,list):self.c.extend(map(dye,c))
  else:self.c.extend([dye(c)]*len(v))
 def rows(self,rows,c,sm=True,loop=False,caps=False):
  n=len(rows[0]);v=[pt for row in rows for pt in row];f=[]
  for k in range(0,len(v)-n,n):
   for j in range(n if loop else n-1):
    i=k+j;l=k+(j+1)%n;f.append((i,l,l+n,i+n))
  if caps:f.extend([list(range(n))[::-1],list(range(len(v)-n,len(v)))])
  self.add(v,f,c,sm)
 def pole(self,a,b,r,c,end=None,n=9,sm=True):
  a,b=V(a),V(b);d=(b-a).normalized();u=d.cross(Y if abs(d.y)<.91 else X).normalized();v=d.cross(u)
  self.rows([[p+rad*(cos(i*tau/n)*u+sin(i*tau/n)*v) for i in range(n)] for p,rad in ((a,r),(b,r if end==None else end))],c,sm,True,True)
 def box(self,p,size,c,rot=0,bev=.04):
  a,b,d=[i*.5 for i in size];v=min(bev,a*.4,b*.4,d*.4);p=V(p)
  m=Matrix.Rotation(rot,3,'Z') if isinstance(rot,(float,int)) else rot
  rows=[]
  for h,k in [(-d,v),(-d+v,0),(d-v,0),(d,v)]:
   rows.append([p+m@V((i,j,h)) for i,j in [(a-k,-b+v),(a-k,b-v),(a-v,b-k),(-a+v,b-k),(-a+k,b-v),(-a+k,-b+v),(-a+v,-b+k),(a-v,-b+k)]])
  self.rows(rows,c,False,True,True)
 def ball(self,p,size,c,n=9,m=5):
  a,b,d=size if isinstance(size,tuple) else (size,)*3
  self.rows([[V(p)+V((a*cos(t)*cos(l),b*sin(t)*cos(l),d*sin(l))) for t in [tau*i/n for i in range(n)]] for l in np.linspace(-1.54,1.54,m+1)],c,True,True,True)
 def save(self,name,mat,col=None):
  me=mesh(name,self.v,self.f,self.c,mat,self.sm)
  if col:return obj(name,me,col)
  kit[name]=me
def blend(a,b,t):return mix(a,b,t[...,None])
def grid(color,mat,name,col,z,sel=None,coords=(x,y)):
 i=np.arange(z.size,dtype=np.int32).reshape(z.shape)[:-1,:-1];n=z.shape[1]
 f=np.stack([i,i+1,i+1+n,i+n],axis=2).reshape(-1,4)
 pts=np.stack([*coords,z],axis=2).reshape(-1,3);c=color.reshape(-1,3)
 if sel is not None:
  ind,f=np.unique(f[sel[:-1,:-1].ravel()],return_inverse=True);f=f.reshape(-1,4);pts=pts[ind];c=c[ind]
 return obj(name,mesh(name,pts.tolist(),f.tolist(),c,mat,True),col)
grass=blend(rgb('53a938'),rgb('c5dc44'),smooth(-.62,.8,M+.31*N+.12*Q+.24*S(.22*y+.08*x)))
grass=blend(grass,rgb('23855a'),.85*smooth(.04,.9,noise(x*.38+78,y*.34)))
sand=blend(rgb('eeac64'),rgb('ffe69b'),smooth(-.6,.67,M+.3*N))
rock=blend(rgb('90544b'),rgb('df915b'),smooth(-.5,.57,M+.2*Q+S(H*2+N)*.25))
c=blend(grass,sand,smooth(5,2,H+M*1.9+.46*N))
c=blend(c,rock,smooth(.58,1.18,grad+N*.22+Q*.12))
c=blend(c,rgb('a76243'),smooth(.88,.12,H+.1*N))
mud=blend(rgb('75412f'),rgb('bf7941'),smooth(-.6,.6,Q+N))
trail=blend(rgb('de8a47'),rgb('ffca79'),smooth(-.8,.68,M+N*.46))
trail=blend(trail,sand,smooth(6,.6,H))
ruts=abs(abs(T+.28*S(A*.31)+.22*S(A*.49))-1.07)
trail=blend(trail,mud,.38*smooth(.56,.09,ruts)*smooth(-1,.1,N+M+.3*Q))
trail=blend(trail,mud,.82*smooth(1.9,.1,abs(T+2.6)+N)*smooth(9,2,abs(A-156)+2*M))
edge=D+N*.55+Q*.28+.35*M
dirt=blend(trail,mud,smooth(4.6,6.8,edge)*.78)
c=blend(c,mud,smooth(8.35,5.75,edge)*.77)
c=blend(c,dirt,smooth(7.2,5.54,edge))
c=blend(c,trail,.86*smooth(3.6,1.25,E+.38*N))
c=blend(c,trail,.56*smooth(3.8,1.2,J+.55*N)*smooth(-39,-29,x)*smooth(45,26,x))
c=blend(c,trail,.38*smooth(3.4,.9,F+N*.45))
c=blend(c,mud,.37*smooth(.69,.06,abs(abs(y+44+.21*S(.31*x))-1.04)+.17*N)*smooth(-36,-28,x)*smooth(39,27,x))
for a0,b0,w0,h0 in [(-46,20,7,4),(-65,-24,9,4),(12,61,8,4),(72,9,4,6),(-16,10,5,3),(38,22,4,2)]:
 pool=bump(a0,b0,w0,h0)+.12*N+.08*Q
 c=blend(c,trail,.75*smooth(.23,.52,pool))
 c=blend(c,mud,smooth(.39,.71,pool))
 c=blend(c,rgb('b06d44'),.55*smooth(.59,.69,pool)*smooth(.86,.71,pool))
for a0,b0,b1 in [(-31,-31,33),(-25,35,75)]:
 drift=x-a0+1.15*S(y*.117)
 wash=smooth(b0,b0+6,y)*smooth(b1,b1-6,y)*smooth(4.85,7,D)
 c=blend(c,rgb('ebc968'),wash*(.31*smooth(3.5,.1,abs(drift)+M+.35*N)+.29*smooth(.82,.06,abs(abs(drift)-1.11)+.16*N)))
c=blend(c,rgb('97c060'),smooth(1.6,0,pad))
# Worn grass on each lip. Warm sun-bleached crests and cool damp swales.
for u,v in [(-31,-12),(-31,6),(-31,24),(-25,49)]:
 wear=smooth(5.9,2.2,abs(x-u)+.47*M+.32*N)*smooth(6,1,abs(y-v)+.21*N)
 c=blend(c,rgb('ffcc60'),wear*.52)
 c=blend(c,rgb('38863d'),.41*bump(u,v+8,9,3.5)*smooth(4,7,D))
drift=x+31+.43*S(y*.26)
c=blend(c,rgb('df993e'),.52*smooth(.79,.08,abs(abs(drift)-1.08)+.16*N)*smooth(-30,-21,y)*smooth(32,23,y))
c=blend(c,trail,.92*marks)
c=blend(c,mud,.34*marks*smooth(.73,.08,abs(abs((y+3)*(y>-18)+(y+32)*((y<=-18)&(y>-50))+(y+62)*(y<=-50)+.24*S(x*.46))-1.08)+.13*N))
# A sandy service oval and garage entrance fading into the field.
apron=np.minimum(circle-23,np.maximum(lane-5,abs(y-104)-56))
c=blend(c,trail,smooth(3,-1,apron+1.2*N+M))
c=blend(c,mud,.38*smooth(.71,.1,abs(abs(x-32+.23*S(.36*y))-1.12)+.29*N)*smooth(60,46,abs(y-104)))
c=blend(c,trail,.68*smooth(2,.4,abs(circle-24.5)+M))
for _,ax,ay,dx,dy,length,h0 in stunts:
 t=(x-ax)*dx+(y-ay)*dy;w=abs((y-ay)*dx-(x-ax)*dy)
 c=blend(c,trail,smooth(5.5,1.1,w+N)*smooth(-32,-8,t)*smooth(3,1,t)*.82)
 c=blend(c,mud,.47*smooth(.62,.17,abs(w-1.05)+.19*N)*smooth(-32,-8,t)*smooth(3,1,t))
# Dusty ground round the shared foundations, and a worn way in from the nearest road.
for g,h0 in foundations:
 w=g.outside(x,y)
 if w.min()>0:continue
 q=np.vstack([l[:,:2] for l in lines]);q=q[np.hypot(q[:,0]-g.x,q[:,1]-g.y).argmin()]
 dx,dy=q[0]-g.x,q[1]-g.y;l=hypot(dx,dy);t=((x-g.x)*dx+(y-g.y)*dy)/l
 way=np.where((t>0)&(t<l),abs((x-g.x)*dy-(y-g.y)*dx)/l,99)
 c=blend(c,trail,.8*smooth(3.4,.4,np.minimum(w+.9*N+.5*M,(way-1.1+.7*N)*1.3))*smooth(4.9,6.4,D))
 c=blend(c,mud,.4*smooth(.6,.1,abs(way-1.05+.16*N))*(w>0)*smooth(4.9,6.4,D))
terrain=grid(c,soil,'Sunbreak • ground',landC,H)
road=grid(c,soil,'Switchback • ochre road',landC,H+.012,((D<8.5)|(apron<3))&((abs(x-1.5)>13)|(abs(y+22)>9)))
trailObj=grid(c,soil,'Keepers trail',landC,H+.019,(E<4.5)&(D>7.6)&(apron>2.9))
exec(open('source/tracks.py').read())
# shallow lagoon, onshore spume
fizz=smooth(-.135,-.01,H+.055*Q+.035*N)
depth=H-4.8*smooth(182,225,rim)*smooth(0,-.2,H)-1.13*smooth(0,-.16,H)
ocean=blend(rgb('0377b8'),rgb('0ee4d1'),smooth(-5.3,-.81,depth+.48*N+.82*M))
ocean=blend(ocean,rgb('aaffed'),.64*smooth(-1.94,-.1,depth+Q*.24))
ocean=blend(ocean,rgb('f4ffff'),fizz)
ocean=blend(ocean,rgb("067ab4"),smooth(253,266,outer))
grid(ocean,wet,'Reef • tide',sea,.039*N+.018*Q,H<4)
deep=Batch();deep.add([(-980,-980,-.12),(980,-980,-.12),(980,980,-.12),(-980,980,-.12)],[(0,1,2,3)],'067ab4');deep.save('Pelagic',wet,sea)
coral='ff4924';butter='ffbc14';mint='00cec3';navy='17324a';milk='fff2cb';hemp='f6c677';aqua='008a9a';iron='375368';red='c52c22'
timbers=['b66035','d98540','ea9953','ad5730','ebac64']
# basalt, weathered into offset strata
for idx in range(8):
 b=Batch();n=9+idx%3
 ang=[(i+rand(-.19,.19))*tau/n for i in range(n)]
 rr=[rand(.82,1.15) for i in ang];rows=[];cl=[];hue=pick(['c27e61','947277','d29065','dea772','9e6e60','b17256','d89c74','ad8269'])
 dx,dy=rand(-.36,.36),rand(-.31,.31)
 for h,r,k in [(-.33,.81,.57),(.02,1,.71),(.29,1,.96),(.32,.94,.71),(.37,.99,.93),(.79,.89,1),(.95,.76,1.1),(1,.55,1.18)]:
  rows.append([V((cos(t)*r*rr[i]+dx*h,sin(t)*r*rr[i]+dy*h,h+(.04+.036*(idx%4))*sin(2*t+idx)+.04*cos(t+idx)+rand(-.023,.023))) for i,t in enumerate(ang)])
  cl.extend([rgb(hue)*k*rand(.86,1.09) for t in ang])
 b.rows(rows,cl,False,True,True);b.save('Tuff %02d'%idx,stone)
for i in range(5):
 b=Batch()
 for j in range(6):
  a=polar(j*2.4)*rand(.08,.95)
  b.ball(a+Z*.02,(rand(.064,.195),rand(.06,.141),rand(.04,.134)),pick(['ebc184','bb683b','8f4935','ffe3ae','e3985e']),6,3)
 b.save('Shingle %02d'%i,stone)
def frond(b,p,t,l,w,pitch,bend,hue,split=True,n=10):
 d=polar(t);side=polar(t+pi/2)
 rows=[];cl=[]
 notches=[ran.sample(range(3,n),3) if split else [] for _ in range(2)]
 for j in range(n+1):
  u=j/n;mid=p+l*(d*u+Z*(pitch*u-bend*u*u)+side*.053*sin(5*u))
  breadth=w*(sin(pi*(u*.98+.01))**.68)*(.82+.4*u)
  slope=.25*sin(t*5+u*5)
  rows.append([mid+(side*k+Z*(slope*k-.47*abs(k)))*breadth*(.32 if abs(k)==1 and j in notches[int(k>0)] else 1) for k in [-1,-.11,0,.11,1]])
  col=rgb(hue)*(.34+u*.95);cl.extend([col*.79,col,col*1.55+rgb('322700'),col*1.17,col*.94])
 b.rows(rows,cl)
for idx in range(5):
 b=Batch();h=rand(6.6,9.2);tilt=rand(.7,3.8)
 def trunk(u):return V((tilt*u**1.55,.49*sin(4*u),h*u))
 for i in range(15):
  t=i/15;r=.22+.23*(1-t)**2
  b.pole(trunk(t)-Z*.025,trunk(t+.068),r,pick(['a55229','94452b','ba6732','d47e39']),r*.88,10)
  b.pole(trunk(t),trunk(t+.011),r*1.055,'e69753',r*1.045,n=12)
 for i in range(6):
  d=polar(i*tau/6)
  b.pole(d*.56-Z*.28,trunk(.12),.18,'9f542e',.1)
 for j in range(17):
  l=rand(3.3,5.31)*(1-.021*j)
  frond(b,trunk(1),2.399*j,l,l*rand(.123,.181),.23+j*.084,rand(.64,.96),pick((['00844a','06744d','138f3d'] if j<7 else ['81bd18','4eae24','a6ce21','29b525'])),True,13)
 for j in range(7):b.ball(trunk(.968)+polar(j*2.39)*.41+Z*rand(-.24,.12),(.26,.27,.33),pick(['de8522','ad591a','ffb724']),7,4)
 b.save('Coconut • wind %d'%idx,leaf)
for idx in range(6):
 b=Batch()
 for j in range(13):
  l=rand(.68,1.19)*(1-.024*j)
  frond(b,V((0,0,-.06)),j*2.4,l,l*rand(.125,.247),.51+j*.137,.53,pick([['007750','119c50','46c02b'],['399d28','8ecd14','a4d425'],['009d80','187d55','24b34a']][idx%3]),False,5)
 if idx>2:
  for j in range(3):
   p=polar(j*2.399)*rand(.11,.43)+Z*rand(.74,1.3)
   b.pole((0,0,0),p,.023,'267733',.014,n=5)
   for k in range(6):
    m=p+Z*(k*.057);b.pole(m,m+polar(k*2.4)*.125+Z*.137,.07,[coral,'ff7614',butter][k//2],.009,6)
 b.save('Heliconia %d'%idx,leaf)
for idx in range(4):
 b=Batch()
 for j in range(22):
  t=rand(0,tau);p=polar(t)*rand(.04,.68)-Z*.1;d=polar(t+1);l=rand(.22,.67)
  b.add([p-d*.065,p+d*.065,p+Z*l+polar(t)*l*.55],[(0,1,2)],['417514','618e1e',pick(['d1eb35','ffda49','a9d724','82d02c'])])
 if idx==2:
  for j in range(5):
   p=polar(j*2.39)*rand(.1,.55)+Z*rand(.23,.48)
   b.pole(p-Z*.45,p,.013,'438814',n=4)
   for k in range(5):b.ball(p+polar(k*1.256)*.082,(.066,.066,.049),milk,5,3)
   b.ball(p+Z*.04,.059,butter,6,3)
 b.save('Sea oats %d'%idx,leaf)
for idx in range(4):
 b=Batch()
 for j in range(9+idx):
  p=polar(j*2.39)*rand(.07,1.15)*(.57 if j<4 else 1)+Z*(rand(.46,.87) if j<4 else .2)
  r=rand(.34,.71);b.ball(p,(r,r*rand(.63,1.04),r*rand(.55,1.23)),pick(['437f1f','729e11','89c926','2d9127','40a334'] if idx%2 else ['197344','139347','43ae31','248d27']),8,4)
 b.save('Wax myrtle %d'%idx,leaf)
exec(open('source/meadow.py').read())
print('Landscape',len(data.objects),flush=True)
exec(open('source/structures.py').read());exec(open('source/harbour.py').read());exec(open('source/daylight.py').read())
