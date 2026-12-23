# Glare 08 and every upgrade part. Run: blender -b -P build.py -- save      Quick look without Blender: python look.py
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.dont_write_bytecode=True
from kit import *
bpy.ops.wm.read_factory_settings(use_empty=True)
scn=bpy.context.scene;scn.unit_settings.system='METRIC';bpy.context.preferences.filepaths.save_version=0
MATS=materials();P={}
def done(name,origin=O,parent=None,angle=42,rot=(0,0,0)):o=finish(name,V(origin),P.get(parent),MATS,angle);o.rotation_euler=[radians(a) for a in rot];P[name]=o;return o
def pivot(name,origin,parent=None):start();return done(name,origin,parent)
EZ=14.2;R=2.15;E=Z*EZ                          # middle and radius of the big eye
LR=R+.13                                       # the eyelids slide just outside the eye
sph=lambda r,t,f:E+r*V((sin(radians(f)),-cos(radians(f))*cos(radians(t)),cos(radians(f))*sin(radians(t))))   # t up, f to the side
pivot('GL_Root',O);pivot('GL_Sway',Z*2.95,'GL_Root');pivot('GL_Crane',Z*9.1,'GL_Sway');pivot('GL_Yaw',Z*10.3,'GL_Crane');pivot('GL_Pitch',E,'GL_Yaw')

# ── the house at the bottom
start()
lat(O,Z,[(0,2.42),(.06,2.5),(.34,2.5),(.44,2.4),(.5,2.1)],cream,40,rep=5);lat(O,Z,[(.0,2.56),(.2,2.56),(.24,2.5)],navy,40,False,rep=5)
for i in range(20):a=tau*(i+.5)/20;d=polar(a);box(d*2.47+Z*.34,(.05,.09,.22),navy,0,(Z.cross(d),d,Z))
lat(O,Z,[(.48,2.0),(2.72,1.86)],teal,40,False,rep=4)
for i in range(20):a=tau*i/20;d=polar(a);beam(d*2.0+Z*.5,d*1.87+Z*2.7,(.1,.07),teal)
for z,r in((.58,2.08),(2.52,1.98)):level(z,r,.16,orange,.03,40)
lat(O,Z,[(2.66,1.95),(2.7,2.14),(2.84,2.2),(2.95,2.14),(2.97,1.5)],navy,40,rep=3);pins(Z*2.93,Z,2.0,16,.06,brass)
# front door with a peephole, a lamp and a doormat that says NO.
p=F*2.0+Z*1.42;arch=[(-.58,-.9),(.58,-.9),(.58,.45)]+[(.58*cos(t),.45+.58*sin(t)) for t in[pi*i/10 for i in range(1,10)]]+[(-.58,.45)]
slab(p+F*.02,X,Z,F,[(a*1.2,b*1.1+.03) for a,b in arch],.3,navy,.05);slab(p+F*.14,X,Z,F,arch,.16,orange,.03)
for x in(-.29,0,.29):box(p+F*.225+X*x-Z*.25,(.03,1.2,.02),navy,0,(X,Z,F))
box(p+F*.24+Z*.52,(.5,.17,.06),rub,.02,(X,Z,F));eyeball(p+F*.2+Z*.52,.075,F,iris,.5,40,10);box(p+F*.29+Z*.585,(.5,.07,.05),brass,.01,(X,Z,F))
rod(p+F*.2+X*.4-Z*.2,p+F*.36+X*.4-Z*.2,.05,brass,10);ball(p+F*.4+X*.4-Z*.2,.1,brass,12,8)
for z in(-.55,.2):box(p+F*.24-X*.36+Z*z,(.4,.09,.05),brass,.015,(X,Z,F))
q=F*2.18+Z*2.62;pipe([q+Y*.25,q+Z*.12,q+F*.28+Z*.08,q+F*.36-Z*.05],.045,brass,8);lat(q+F*.36-Z*.0,-Z,[(0,.08),(.05,.2),(.16,.26)],navy,16);ball(q+F*.36-Z*.17,.13,glow,12,8)
box(F*2.98+Z*.06,(1.5,.95,.12),mat,.02);pic(F*2.98+Z*.125,X,Y,1.42,.88,mat)
# portholes, the sign that counts, the sign that warns
for s in(-1,1):
 d=polar(radians(90+s*58));q=d*1.93+Z*1.62;rod(q-d*.1,q+d*.12,.44,brass,24,.04);cap(q+d*(.12-.42),.6,40,window,0,d,2,20,);pins(q+d*.1,d,.37,8,.035,steel)
d=polar(radians(-42));plate(d*1.98+Z*1.52,d,1.72,1.72,days,tilt=-.05)
d=polar(radians(-138));plate(d*1.98+Z*1.5,d,1.6,1.6,isaw,tilt=.07)
# fuse box and cable at the back, a coil of rope, a cup for 139 years without a blink
box(Y*2.12+Z*1.5,(1.0,.45,1.5),orange,.05);box(Y*2.36+Z*1.5,(.82,.06,1.3),navy,.02);pipe([Y*2.2+X*.3+Z*2.2,Y*2.3+X*.3+Z*2.6,Y*2.32+X*.3+Z*3.0,Y*1.9+X*.3+Z*3.4],.07,rub,8)
for i,x in enumerate((-.25,.05,.35)):rod(Y*2.38+X*(x-.05)+Z*1.75,Y*2.46+X*(x-.05)+Z*1.75,.07,(red,sun,teal)[i],10)
for i in range(4):ring(polar(radians(158))*2.62+Z*(.12+.13*i),Z,.36-.02*(i%2),.075,rope,18,6)
q=polar(radians(-72))*2.75;lat(q,Z,[(0,.2),(.1,.2),(.12,.07),(.3,.06),(.42,.17),(.75,.24),(.78,.2),(.5,.05)],sun,16)
for s in(-1,1):pipe([q+X*s*.2+Z*.7,q+X*s*.36+Z*.62,q+X*s*.33+Z*.46,q+X*s*.15+Z*.42],.028,sun,6)
for i,(a,dist,r) in enumerate(((20,2.75,.62),(38,2.95,.42),(200,2.8,.55),(215,3.0,.38),(118,2.85,.5),(-20,2.9,.4),(-165,2.95,.36))):rock(polar(radians(a))*dist+Z*.05,r,steel if i%3==1 else navy,i)
done('GL_House',O,'GL_Root')
CP=polar(radians(-42))
def counter(name,lo):
 start();d=CP;u=Z.cross(d);t=-.05;U=u*cos(t)+Z*sin(t);W=Z*cos(t)-u*sin(t);q=d*2.15+Z*1.52-W*.27;box(q,(1.34,.62,.1),rub,.03,(U,W,d),.06);pic(q+d*.055,U,W,1.26,.54,count,(0,lo,1,lo+.5));done(name,q,'GL_House')
counter('GL_Counter',.5);counter('GL_KO_Counter',0)

# ── the striped shaft
def shaft(name,cols,extra=None):
 start();spiral(2.95,9.02,1.5,.98,cols,1.05,56,30,-.06,6)
 lat(O,Z,[(2.95,1.62),(3.08,1.66),(3.2,1.6),(3.22,1.46)],orange,40,False,rep=3);lat(O,Z,[(8.86,1.0),(8.9,1.1),(9.06,1.12),(9.12,1.06),(9.12,.86)],orange,40,False,rep=3)
 for a,z in((62,4.4),(168,6.0),(-78,7.35)):                     # little windows climb round her
  d=polar(radians(a));r=1.5-.52*(z-2.95)/6.07;q=d*(r-.02)+Z*z;u=Z.cross(d);w=[(-.27,-.42),(.27,-.42),(.27,.18)]+[(.27*cos(t),.18+.27*sin(t)) for t in[pi*i/8 for i in range(1,8)]]+[(-.27,.18)]
  slab(q+d*.03,u,Z,d,[(x*1.35,y*1.22) for x,y in w],.2,navy,.03);fan(q+d*.14,u,Z,w,window,.45);box(q+d*.16-Z*.5,(.86,.3,.1),orange,.02,(u,d,Z))
  for s in(-1,1):box(q+d*.1+u*s*.5-Z*.04,(.26,.84,.07),teal,.015,(u,Z,d))
 for x in(-.24,.24):rod(Y*1.62+X*x+Z*3.1,Y*1.14+X*x+Z*9.0,.04,steel,6)
 for i in range(13):z=3.4+i*.44;y=1.62-.48*(z-3.1)/5.9;rod(Y*y-X*.24+Z*z,Y*y+X*.24+Z*z,.03,steel,6)
 if extra:extra()
 done(name,Z*2.95,'GL_Sway')
shaft('GL_Shaft',[navy,cream])
start();q=F*1.4+Z*5.0;plate(q-F*.02,F,1.62,1.62,plate08)
for s in(-1,1):beam(F*1.0+X*s*.6+Z*5.0,q+X*s*.6,(.18,.18),navy)
done('GL_Plate',Z*2.95,'GL_Sway')

# ── spyglass neck and gallery: she can crane her neck and stretch it by several metres
start()
lat(O,Z,[(5.5,.7),(5.6,.76),(9.0,.76)],brass,32,rep=2)
for z in(6.4,7.6):level(z,.8,.14,orange,.03,32)
lat(O,Z,[(9.1,.8),(9.16,1.0),(9.3,1.12),(9.52,1.75),(9.6,2.0),(9.74,2.04),(9.86,2.0),(9.88,.7)],navy,44,rep=4);ring(Z*9.73,Z,2.02,.09,orange,44,8)
for i in range(8):
 d=polar(tau*(i+.5)/8);u=Z.cross(d);bar([d*1.12+Z*9.2,d*1.3+Z*9.38,d*1.62+Z*9.5,d*1.94+Z*9.6],.16,.14,orange,u)
for i in range(16):
 d=polar(tau*i/16)*1.93;rod(d+Z*9.86,d+Z*10.42,.035,navy,6);ball(d+Z*10.46,.075,brass,8,6)
ring(Z*10.4,Z,1.93,.045,navy,48,6);ring(Z*10.15,Z,1.93,.03,navy,48,6)
level(10.0,.86,.3,brass,.04,32);lat(O,Z,[(10.12,1.12),(10.3,1.12)],steel,32,rep=2)
for i in range(20):d=polar(tau*i/20);box(d*1.15+Z*10.21,(.14,.14,.17),steel,.02,(Z.cross(d),d,Z))
done('GL_Gallery',Z*9.1,'GL_Crane')

# ── the fork that carries the eye
start()
level(10.42,1.0,.24,orange,.04,32);level(10.6,.66,.22,navy,.03,24)
arc=[(-2.92,14.2),(-2.94,13.2),(-2.86,12.2),(-2.5,11.42),(-1.8,10.96),(-.9,10.82),(0,10.8)]
pts=[V((x,0,z)) for x,z in arc];pts+=[V((-q.x,0,q.z)) for q in pts[-2::-1]];ww=[.62,.56,.5,.5,.5,.52,.56];bar(pts,ww+ww[-2::-1],.72,teal,Y,.09)
bar([q*.0+V((q.x,-.37,q.z)) for q in pts],[.2]*len(pts),.05,cream,Y,.01);bar([V((q.x,.37,q.z)) for q in pts],[.2]*len(pts),.05,cream,Y,.01)
for s in(-1,1):
 c=E+X*s*2.92;rod(c-X*s*.34,c+X*s*.36,.56,navy,28,.06);rod(c+X*s*.34,c+X*s*.46,.42,brass,24,.04);rod(c+X*s*.44,c+X*s*.62,.16,brass,12,.02)
 for a in(.5,.5+pi):d=Y*cos(a)+Z*sin(a);ball(c+X*s*.56+d*.24,(.08,.24,.13),brass,10,6,(X,d,X.cross(d)))
 pins(c+X*s*.33,X*s,.49,8,.04,steel);rod(E+X*s*2.44,E+X*s*2.7,.3,brass,18,.03)
 bolt(V((s*2.72,-.36,11.8)),F,.09,brass);bolt(V((s*1.35,-.36,10.88)),F,.09,brass)
done('GL_Yoke',Z*10.3,'GL_Yaw')

# ── her head: a round housing that is open at the front, with a long strict nose
HR=R+.36;OPEN=60
def hood(name,skinm,rim=brass,band=orange,nosem=teal,warts=True,wart=orange):
 start();rows=[];n=52
 for j in range(17):
  a=radians(OPEN+(180-OPEN)*j/16*.998);rows.append([E+HR*(F*cos(a)+(X*cos(t)+Z*sin(t))*sin(a)) for t in[tau*i/n for i in range(n)]])
 join(rows[::-1],skinm,n,True,False,rep=3)
 y,r=HR*cos(radians(OPEN)),HR*sin(radians(OPEN));ring(E+F*y,F,r-.02,.13,rim,n,10);join([[E+F*y+q*(X*cos(t)+Z*sin(t)) for t in[tau*i/n for i in range(n)]] for q in(r-.02,LR*sin(radians(OPEN-4)))],navy,n,True,False)
 for a,w in((96,.13),(150,.1)):
  c,q=cos(radians(a)),sin(radians(a));lat(E+F*HR*c,F,[(-w,HR*sin(radians(a+3))+.01),(-w*.8,HR*q+.06),(w*.8,HR*q+.06),(w,HR*sin(radians(a-3))+.01)],band,n,False,rep=3)
 for i in range(24):
  t=tau*(i+.5)/24;d=X*cos(t)+Z*sin(t)
  a=radians(70);w=F*cos(a)+d*sin(a);bolt(E+w*HR,w,.055,steel)
 for i in range(5):                               # cooling slots at the back
  z=(i-2)*.34;w=.9*cos(z*.9);q=E+Y*(sqrt(HR*HR-z*z)-.02)+Z*z;v=(Y+Z*z/HR).normalized();box(q+v*.04,(w*1.5,.2,.1),rim,.02,(X,Z,v),.08);box(q+v*.09,(w*1.3,.09,.04),dark,.01,(X,Z,v),.04)
 # nose: thin, hooked and held rather high
 rows=[]
 for y_,zr,zb,w in((-1.2,-1.86,-2.42,.30),(-1.5,-1.80,-2.46,.34),(-1.9,-1.76,-2.50,.38),(-2.25,-1.82,-2.52,.42),(-2.55,-2.0,-2.50,.36),(-2.82,-2.19,-2.47,.24),(-3.0,-2.29,-2.41,.11)):
  h=zr-zb;q=[(0,zr),(.3*w,zr-.1*h),(.62*w,zr-.42*h),(.98*w,zr-.78*h),(.8*w,zb+.02*h),(.3*w,zb)];q+=[(-x,z) for x,z in q[:0:-1]];rows.append([E+V((x,y_,z)) for x,z in q])
 join(rows[::-1],nosem,11,True,True)
 for s in(-1,1):ball(E+V((s*.36,-2.08,-2.36)),(.17,.34,.17),nosem,12,8);ball(E+V((s*.33,-2.24,-2.5)),(.09,.15,.05),dark,8,5)
 if warts:ball(E+V((.27,-2.4,-2.0)),.095,wart,10,7)
 done(name,E,'GL_Pitch')
hood('GL_Hood',navy)
start()                                           # roof
c=E+Z*(HR-.32);rows=[]
for h,r in((0,1.18),(.05,1.42),(.16,1.46),(.24,1.36),(.5,1.12),(.74,.78),(.92,.4),(1.02,.2)):rows.append([c+Z*h+polar(tau*i/40)*r*(1+.035*cos(tau*i/40*10)*(h>.2)) for i in range(40)])
join(rows,orange,40,True,True,rep=2);ring(c+Z*.1,Z,1.44,.07,navy,40,8);lat(c+Z*1.0,Z,[(0,.3),(.08,.32),(.14,.16),(.2,.13)],brass,18);ball(c+Z*1.3,.17,brass,14,8)
done('GL_Roof',E,'GL_Pitch')
start();c=E+Z*(HR+1.02);rod(c,c+Z*.62,.035,navy,6);a=c+Z*.42                      # weather vane
bar([a-Y*.75,a+Y*.6],.05,.05,navy,X,.01);slab(a-Y*.86,Y,Z,X,[(-.26,0),(.14,-.19),(.14,.19)],.05,red,.01);slab(a+Y*.62,Y,Z,X,[(-.2,-.05),(.26,-.22),(.14,0),(.26,.22),(-.2,.05)],.05,red,.01);ball(c+Z*.66,.075,brass,10,6)
done('GL_Vane',c,'GL_Pitch')

# ── eyelids. Turning them on X opens and shuts the eye
def lids(pre,m,line=navy,lash=navy,brass_=brass):
 start();T0=21;at=shell(E,LR,T0,T0+92,m,84,12,28,.085,2);pipe([at(T0,-83+166*i/28,-.03) for i in range(29)],.075,line,8)
 for dt in(17,):pipe([at(T0+dt,-60+120*i/20,.0) for i in range(21)],.03,line,6)
 for f,L in((-66,.42),(-47,.5),(-24,.46),(0,.42),(24,.46),(47,.5),(66,.42)):    # lashes
  a=at(T0,f,-.03);o=(a-E).normalized();s=X*sin(radians(f))*.65;pipe([a,a+(o+s*.4)*L*.45+Z*.03,a+(o+s)*L*.85+Z*.2,a+(o*.95+s*1.3)*L+Z*.42],[.085,.075,.05,.008],lash,7)
 done(pre+'LidTop',E,'GL_Pitch')
 start();B0=-40;at=shell(E,LR,B0,B0-70,m,84,9,28,.085,2);pipe([at(B0,-83+166*i/28,-.03) for i in range(29)],.075,line,8);pipe([at(B0-9,-45+90*i/16,0) for i in range(17)],.03,line,6);done(pre+'LidBottom',E,'GL_Pitch')
lids('GL_',teal)
# ── two bushy white eyebrows: this is where her opinion lives
BR={-1:E+V((-1.02,-1.95,2.14)),1:E+V((1.02,-1.95,2.14))}
def brow(name,s,m):
 'overlapping locks of hair, combed outward and up'
 start();o=BR[s];c=[sph(HR+q,t,s*f) for t,f,q in((45,1,.48),(47.5,6,.52),(51.5,13,.54),(55,21,.55),(57.5,30,.54),(57.5,39,.52),(54,48,.48),(48,57,.44))];w=[.10,.24,.31,.32,.29,.23,.15,.03]
 pipe(c,w,m,14)
 for i,L in((1,.62),(2,.86),(3,.98),(4,.98),(5,.86),(6,.7)):
  d=(c[i+1]-c[i-1]).normalized();up=(c[i]-E).normalized();v=up.cross(d).normalized()*s;v=v if v.z>0 else -v;q=w[i];a=c[i]+v*q*.35
  pipe([a-d*q*.7,a+d*L*.2+v*.12+up*.05,a+d*L*.58+v*.30+up*.06,a+d*L*.95+v*.62+up*.02],[q*.55,q*.86,q*.58,.012],m,9)
 done(name,o,'GL_Pitch')
for s,n in((-1,'L'),(1,'R')):brow('GL_Brow_'+n,s,cream)
# ── the eye itself
start();ball(E,R,white,48,28,(Z,X,Y),2);done('GL_Eye',E,'GL_Pitch')
def irisp(name,m):start();cap(E,R,33,m,.025,F,8,48);r=R+.025;ring(E+F*r*cos(radians(33)),F,r*sin(radians(33)),.03,navy,48,6);done(name,E,'GL_Eye')
irisp('GL_Iris',iris)
start();cap(E,R,15.5,pupil,.07,F,4,36);cap(E,R,15.5,pupil,.03,F,1,36)
cap(E,R,3.6,lotion,.10,V((-.115,-1,.125)),2,16);cap(E,R,1.5,lotion,.10,V((.09,-1,-.10)),1,10);done('GL_Pupil',E+F*R,'GL_Eye')

exec(compile(open(HERE+'/searchlight.py',encoding='utf8').read(),'searchlight.py','exec'))
exec(compile(open(HERE+'/lookout.py',encoding='utf8').read(),'lookout.py','exec'))
exec(compile(open(HERE+'/effects.py',encoding='utf8').read(),'effects.py','exec'))

from tiers import *
def tri(o):return sum(len(p.vertices)-2 for p in o.data.polygons) if o.data else 0
if 'save' in sys.argv:
 import json,moves
 names=set(BASE+PIVOTS+list(EXTRA)+[n for t in TIERS.values() for n in t[2].split()]);assert names==set(P),names^set(P)
 bpy.context.view_layer.update();root={}
 for g,test in(('Base tower',lambda n:n.startswith('GL_')),('Searchlight path',lambda n:n[0]=='S'),('Lookout path',lambda n:n[0]=='L')):
  c=bpy.data.collections.new(g);scn.collection.children.link(c)
  for n,o in P.items():
   if test(n):scn.collection.objects.unlink(o);c.objects.link(o)
 info={n:d for t in TIERS.values() for n in t[2].split() for d in [t[1].replace('*','')]};info.update(EXTRA)
 for n,o in P.items():
  if n in info:o['part']=info[n]
 def export(path,tex):
  bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=P['GL_Root'];bpy.ops.export_scene.gltf(filepath=path,use_selection=True,export_yup=True,export_extras=True,export_apply=True,export_image_format='AUTO' if tex else 'NONE');bpy.ops.object.select_all(action='DESELECT')
 export(D+'/lighthouse-tower.glb',True);T={0:{n:tri(o) for n,o in P.items()}}
 for lod,ratio in((1,.45),(2,.16)):               # lighter versions: same part names, same pivots, same materials
  T[lod]={}
  for n,o in P.items():
   if not o.data:T[lod][n]=0;continue
   m=o.modifiers.get('Lighter') or o.modifiers.new('Lighter','DECIMATE');m.ratio=max(ratio,min(1,60/max(1,tri(o))));m.use_collapse_triangulate=True
  bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
  for n,o in P.items():
   if o.data:T[lod][n]=len(o.evaluated_get(dg).data.loop_triangles) or sum(len(p.vertices)-2 for p in o.evaluated_get(dg).data.polygons)
  export(D+f'/lighthouse-tower-lod{lod}.glb',False)
 for o in P.values():o.modifiers.clear()
 par={n:(o.parent.name if o.parent else None) for n,o in P.items()};mix=lambda s,l,k:sum(T[k][n] for n in visible(s,l))
 json.dump(dict(base=BASE,pivots=PIVOTS,tiers={t:dict(does=v[0],looks=v[1].replace('*',''),show=v[2].split(),hide=v[3].split()) for t,v in TIERS.items()},crane_lift=LIFT,extra=EXTRA,
  parts={n:dict(parent=par[n],pivot=[round(x,3) for x in o.matrix_world.translation],tilt=[round(degrees(a),1) for a in o.rotation_euler],triangles=[T[k][n] for k in(0,1,2)]) for n,o in P.items()},
  triangles={f'S{s}L{l}':[mix(s,l,k) for k in(0,1,2)] for s,l in MIXES},channels=moves.CHANNELS,poses=moves.POSES,moves=moves.MOVES),open(D+'/parts.json','w',encoding='utf8',newline='\n'),indent=1)
 t=bpy.data.texts.new('show_tier.py');t.write("# Set the two tiers and a pose, then press Run (Alt+P). Poses: "+', '.join(moves.POSES)+"\nSEARCHLIGHT,LOOKOUT=0,0\nPOSE='rest'\nimport bpy\n"+open('tiers.py',encoding='utf8').read()+open('moves.py',encoding='utf8').read().replace('import tiers\n','').replace('tiers.','')+"\nP={o.name:o for o in bpy.data.objects}\non=visible(SEARCHLIGHT,LOOKOUT)\nfor n,o in P.items():\n if o.type=='MESH':o.hide_viewport=o.hide_render=n not in on\npose(P,(SEARCHLIGHT,LOOKOUT),POSE)\n")
 on=visible(0,0)
 for n,o in P.items():
  if o.data:o.hide_viewport=o.hide_render=n not in on
  else:o.empty_display_size=.4
 for sc in bpy.data.screens:
  for a in sc.areas:
   if a.type=='VIEW_3D':v=a.spaces.active;v.shading.type='MATERIAL';v.overlay.show_relationship_lines=False;v.region_3d.view_distance=34;v.region_3d.view_location=Z*8.6;v.region_3d.view_rotation=V((-9,-22,5)).to_track_quat('Z','Y')
 bpy.ops.wm.save_as_mainfile(filepath=D+'/lighthouse-tower.blend',compress=True);print('Saved all',sum(T[0].values()))
