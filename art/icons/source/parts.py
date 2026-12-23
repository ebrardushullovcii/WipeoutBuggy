# Garage parts: the real pieces of hero-buggy, each tested by the rubber duck from its hood.
# ONLY="part-engine" PX=320 SPP=8 blender -b -t 3 -P parts.py
import os
exec(open(os.path.dirname(os.path.abspath(__file__))+'/common.py').read())
begin();stage();SC=bpy.context.scene.collection
with bpy.data.libraries.load(ART+'/hero-buggy/buggy.blend') as (a,b):b.objects=['Motor | Flat four','Running gear','Wheel_RR','Front clip','Grille and lids','Hood duck']
SRC_={o.name:o for o in b.objects}
def world(o):
 me=o.data.copy();me.transform(o.matrix_basis);return me
def grab(name,lo=(-9,)*3,hi=(9,)*3):
 # copy of every loose piece that lies fully inside a box
 bm=bmesh.new();me=world(SRC_[name]);bm.from_mesh(me);seen=set();kill=[]
 for v in bm.verts:
  if v in seen:continue
  st=[v];seen.add(v);g=[]
  while st:
   q=st.pop();g.append(q)
   for e in q.link_edges:
    w=e.other_vert(q)
    if w not in seen:seen.add(w);st.append(w)
  if not all(lo[k]<=p.co[k]<=hi[k] for p in g for k in range(3)):kill+=g
 bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(me);bm.free();return me
def put(me,M=I4):o=bpy.data.objects.new('p',me);SC.objects.link(o);o.matrix_world=M;TMP.append(o);return o
DUCK=world(SRC_['Hood duck']);c=[min(v.co[k] for v in DUCK.vertices) for k in range(3)],[max(v.co[k] for v in DUCK.vertices) for k in range(3)];DUCK.transform(Matrix.Translation((-(c[0][0]+c[1][0])/2,-(c[0][1]+c[1][1])/2,-c[0][2])))
def duck(p,az,s,tilt=(0,0)):return put(DUCK,T(p,(0,0,az),s)@T(r=(tilt[0],tilt[1],0)))
def extra(f):b=B();f(b);o=b.make('x',col=SC);TMP.append(o);return o
def engine():
 # two pipes on fire and one very calm passenger
 put(world(SRC_['Motor | Flat four']));duck((-.05,1.02,1.32),146,2.0)
 def f(b):
  b.mat='glow'
  for s in(-1,1):
   for k,(h,w,c) in enumerate(((.74,.150,'red'),(.55,.115,'orange'),(.36,.075,'glowgold'))):
    for dx,q,l in((-.055,.78,-.10),(.05,1.0,.12)):
     p=V((s*.60+dx,1.80+.05*k,.52));b.tube([p,p+V((0,.05,.28*h*q)),p+V((l*.55*q,.06,.64*h*q)),p+V((l*1.2*q,.05,h*q))],[(w*.75,.06),(w,.07),(w*.6,.05),0],c,12,up=Y,sm=4)
 extra(f);return view(152,12)
def suspension():
 # the real shock, a little fatter so it survives 58 px, and the duck has found the best seat
 me=grab('Running gear',(.33,.86,.42),(.62,1.07,1.08));me.transform(Matrix.Translation((-.48,-.965,-.43)));a=V((.065,-.025,.07));q=(V((-.07,.02,.59))-a).normalized();me.transform(q.rotation_difference(Z).to_matrix().to_4x4()@Matrix.Translation(-a))
 M=T(r=(0,32,0));put(me,M@T(s=(1.75,1.75,1)));duck(M@V((0,-.02,.575)),16,1.45,(0,14))
 def f(b):
  for t,x in((.20,-.24),(.34,-.27),(.48,-.24)):q=M@V((x,0,t));u=(M.to_3x3()@V((-1,0,0)));b.tube([q,q+u*.11],[.012,.024],'cream',9,ends=True)
 extra(f);return view(10,8)
def tires():put(world(SRC_['Wheel_RR']));duck((.99,1.00,1.115),52,2.1,(0,-10));return view(38,10)
def armor():
 # the buggy's nose, and a duck that takes safety seriously
 put(grab('Front clip',(-.9,-9,0),(.9,9,1.35)));put(world(SRC_['Grille and lids']));p=V((0,-1.12,1.06));duck(p,20,1.9)
 def f(b):
  # knight's visor bolted over the grille
  with b.on(T((0,-1.93,.70),(-8,0,0))@FRONT()):
   o=[(-.62,.17),(-.30,.235),(0,.25),(.30,.235),(.62,.17),(.60,-.06),(.42,-.22),(.18,-.30),(0,-.36),(-.18,-.30),(-.42,-.22),(-.60,-.06)];b.prism(o,.09,'chrome','steel',.022)
   for x in(-.38,-.23,-.08,.08,.23,.38):h=.15-.10*abs(x);b.prism([(x-.03,-.17+.22*abs(x)),(x+.03,-.17+.22*abs(x)),(x+.03,h),(x-.03,h)],.02,'ink',None,0,T((0,0,.045)))
   for x,y in((-.55,.10),(.55,.10),(-.50,-.10),(.50,-.10),(0,-.285),(0,.20)):b.ball((x,y,.05),.034,'gold',9,5)
  with b.at(p+V((.035,-.12,.445)),(-8,8,20)):
   b.lathe([(.205,-.02),(.215,0),(.205,.02),(.20,.17),(.17,.21),(0,.22)],'chrome',24);b.ring((0,0,0),.212,.016,'steel',24,6);b.tube([(.19,.0,.05),(.42,.02,.07),(.60,.02,.075)],[.022,.028,.034],'navy',9,ends=True)
 extra(f);return view(20,13)
P_={'part-engine':engine,'part-suspension':suspension,'part-tires':tires,'part-armor':armor};TMP=[]
for n in (os.getenv('ONLY') or ' '.join(P_)).split():
 v=P_[n]();snap(n,v,points(TMP))
 for o in TMP:bpy.data.objects.remove(o,do_unlink=True)
 TMP.clear()
