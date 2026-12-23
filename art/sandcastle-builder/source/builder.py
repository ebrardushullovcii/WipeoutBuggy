# The sandcastle builder on the crowd's own body, for the coast, the desert and the dam. d is the distance, 0 near to 3 far.
#
# The bucket: he loses it over his face in Build_Down, but the crowd has no bone for it. The mesh hangs the neck's own points on chest and head instead,
# so the bone `neck` moves nothing visible. The bucket hangs 9 parts on `head` and 1 part on `neck`. If `neck` moves ten times as far, the bucket moves once.
KEYS['torso']=(0,512,512,256)
HAT={'head':.9,'neck':.1}
HAT_C=V((0,-.035,1.745))                    # middle of the bucket's opening, tilted back a little
HAT_M=T(HAT_C,(-9,0,3))
SP_LOW,SP_NECK,SP_TIP=-.86,1.10,1.94         # the spade along his grip: end of the handle, where the blade begins, its tip. 2.8 m
def free_neck(ob):
 n,c,h=[ob.vertex_groups[k].index for k in('neck','chest','head')]
 for v in ob.data.vertices:
  w={g.group:g.weight for g in v.groups}
  if w.get(n,0)<=0:continue
  t=smoothstep(1.225,1.30,v.co.z);k=w[n];ob.vertex_groups['neck'].remove([v.index])
  for i,a in((c,k*(1-t)),(h,k*t)):
   if a+w.get(i,0)>.001:ob.vertex_groups[i].add([v.index],a+w.get(i,0),'REPLACE')
def cuts(n):return [tau*i/n for i in range(n)]
def bucket(b,d):
 b.bone=HAT;b.on(HAT_M);n=(28,14,10,6)[d];r0,r1,h=.375,.275,.44
 b.lathe([(r0,0),(r1+.012,h)] if d>1 else [(r0,.03),(r0-.025,h*.25),(r1+.035,h*.72),(r1+.012,h*.96),(r1-.02,h)],'bucket',n,cap=False,uv=lambda u,v:(u,v),phase=n/2)   # the name plate looks to the front
 # the rim, and the towers that this bucket makes, upside down like a crown
 if d<3:b.lathe([(r0-.03,.012),(r0+.012,-.012),(r0+.045,.012),(r0+.040,.050),(r0-.004,.066)] if d<2 else [(r0+.04,-.005),(r0+.035,.055)],'plasticdk',n,cap=False)
 if d<2:b.lathe([(r0-.03,.012),(r0-.05,h*.4),(0,h*.42)],'plasticdk',(14,6)[d],cap=False)
 b.lathe([(r1-.02,h),(r1-.075,h-.035),(0,h-.035)] if d<2 else [(r1+.01,h),(0,h)],'plasticdk',n,cap=False)
 k=(6,6,4,3)[d]
 for i in range(k):
  a=tau*(i+.5)/k;w=(.135,.135,.20,.24)[d];b.box((w,.085,.115),'plastic',(.018,.012,0,0)[d],T(((r1-.030)*sin(a),-(r1-.030)*cos(a),h+.035),(0,0,degrees(a))),1)
 if d<3:   # the handle rests on the rim, at the front
  R=r0+.050;q=(16,9,6)[d];b.tube([V((R*cos(t),-R*1.04*sin(t),.055+R*.10*sin(t))) for t in(pi*i/q for i in range(q+1))],(.019,.021,.026)[d],'yellow',(8,5,4)[d],up=Z)
  if d<2:[b.ball((s*(r0+.030),0,.055),(.035,.045,.045),'yellow',8 if d==0 else 6,5 if d==0 else 4) for s in(-1,1)]
 b.M=b.stack.pop()
def spade(b,d):
 b.bone='board';y=LEAN;z=(-Y-y*(-Y).dot(y)).normalized();x=y.cross(z);b.on(frame(x,y,z,GRIP))
 r=(.030,.030,.036,.045)[d];b.tube([(0,SP_LOW+.20,0),(0,SP_NECK+.16,0)],r,'plastic',(10,6,5,3)[d],up=Z,cap=d>1)
 if d<3:   # a D for a handle
  w=.125;P=[(-w,SP_LOW,0),(w,SP_LOW,0),(w*.98,SP_LOW+.09,0),(.03,SP_LOW+.235,0),(-.03,SP_LOW+.235,0),(-w*.98,SP_LOW+.09,0)];b.tube(P,(.030,.030,.034)[d],'yellow',(8,5,4)[d],up=Z,sm=(3,2,0)[d],closed=True)
 else:b.box((.26,.07,.07),'yellow',0,T((0,SP_LOW,0)),1)
 if d<2:b.tube([(0,SP_LOW+.20,0),(0,SP_LOW+.33,0)],.041,'yellow',(10,6)[d],up=Z);b.tube([(0,-.085,0),(0,.10,0)],.036,'plasticdk',(10,6)[d],up=Z)
 N,E=SP_NECK,SP_TIP;L=E-N;half=[(.045,-.03),(.13,.015),(.285,.055),(.325,.12),(.325,.32),(.305,.52),(.235,.70),(.125,.80),(0,.84)] if d<2 else [(.06,-.02),(.32,.08),(.31,.50),(.0,.84)]
 if d==0:half=[tuple(p) for p in catmull([(a,c) for a,c in half],2)]
 half=[(max(0,a),N+c*L/.84) for a,c in half];O=half+[(-a,c) for a,c in half[-2::-1]]
 b.prism(O,.055,'plastic','plasticdk',(.016,.012,0,0)[d],T((0,0,.0)),art=('spade',-.34,N-.04,.34,E+.02))
 if d<2:   # rims at the shoulders, like every spade that broke on the first day of the holidays
  for s in(-1,1):b.tube([(s*.075,N+.055,.012),(s*.285,N+.085,.012),(s*.318,N+.15,.012),(s*.318,N+.42,.012)],(.026,.026),'plastic',(7,5)[d],up=Z,sm=(2,0)[d],ends=d==0)
  b.tube([(0,N-.08,.0),(0,N+.10,.012),(0,N+.34,.016)],[.045,.050,.012],'plastic',(8,5)[d],up=Z)
 b.M=b.stack.pop()
def mustache(b,d):
 b.bone='head'
 for s in(-1,1):
  P=[hp(0,-.985,.292),hp(s*.20,-1.065,.292),hp(s*.50,-1.01,.238),hp(s*.84,-.80,.262),hp(s*1.06,-.60,.385),hp(s*1.00,-.575,.500),hp(s*.88,-.68,.500)];r=[(.022,.030),(.040,.046),(.042,.046),(.032,.034),(.023,.024),(.016,.016),(.005,.005)]
  if d==3:P,r=[P[0],P[2],P[4]],[(.04,.05),(.055,.05),(.02,.02)]
  if d==2:P,r=[P[0],P[2],P[3],P[4],P[5]],[(.03,.04),(.05,.05),(.036,.036),(.026,.026),(.01,.01)]
  b.tube(P,r,'hair',(10,7,5,3)[d],up=Z,sm=(3,2,0,0)[d])
def face(b,d):
 mustache(b,d);b.bone='head'
 if d<2:   # round black glasses. Every architect has them
  for s in(-1,1):
   c=V((s*.112,-.396,1.545));dr=V((s*.26,-1,.03));b.ring((0,0,0),(.104,.110),(.0125,.015)[d],'ink',(24,11)[d],(6,3)[d],M=aim(c,dr))
   b.tube([c+V((s*.100,.030,.020)),(s*.290,-.20,1.575),(s*.315,-.075,1.56)],[(.010,.012)]*3,'ink',(5,4)[d],up=Z)
  b.tube([(-.017,-.424,1.572),(0,-.430,1.580),(.017,-.424,1.572)],.010,'ink',(6,4)[d],sm=(2,0)[d])
 elif d==2:[b.ring((0,0,0),(.100,.106),.02,'ink',6,3,M=aim(V((s*.104,-.400,1.545)),V((s*.2,-1,.03)))) for s in(-1,1)]
 # what is left of his hair, all around under the bucket
 if d<2:
  n=(13,8)[d]
  for i in range(n):
   t=radians(62+236*i/(n-1));u,w=sin(t),-cos(t);k=.96+.05*(i%2);b.tube([hp(u*1.02,.10+w*.92,.86),hp(u*1.13*k,.10+w*1.08*k,.68),hp(u*1.12*k,.10+w*1.07*k,.50),hp(u*1.03,.10+w*1.00,.40+.03*(i%2))],[(.05,.035),(.078,.050),(.068,.046),(.012,.012)],'hair',(7,5)[d],up=V((w,-u,0)),sm=(2,0)[d])
 else:b.loft([(hp(0,.17,.44),X*A_*1.06,Y*A_*.90),(hp(0,.17,.84),X*A_*1.12,Y*A_*.98)],'hair',(8,5)[d-2],True,ring=lambda i,a,c:(a,max(c,-.25)))
 # the pencil behind his right ear, for corrections
 if d<3:
  p=hp(-1.27,-.36,.70);v=V((-.30,-.66,.62)).normalized();q=lambda t:p+v*t;m=(6,6,4)[d];r=.026 if d<2 else .034
  b.tube([q(-.20),q(.10)],r,'pencil',m,up=Z);b.tube([q(.10),q(.158)],[r,.009],'trim',m,up=Z,cap=False);b.tube([q(-.262),q(-.225)],r*1.04,'pink',m,up=Z)
  if d<2:b.tube([q(.155),q(.183)],[.0105,.001],'ink',m,up=Z,cap=False);b.tube([q(-.230),q(-.195)],r*1.12,'steel',m,up=Z)
def tie(b,d,z=1.188,y=-.232,k=1):
 b.bone='chest';c=V((0,y,z))
 for s in(-1,1):
  if d<2:b.on(Matrix.Translation(c)@T(r=(-6,0,0),s=k));b.loft([(V((s*x,-.012*q,.0)),V((0,.030*q,0)),V((0,0,h))) for x,h,q in((.012,.026,1),(.055,.052,1.3),(.110,.078,1.5),(.150,.082,1.1),(.160,.070,.5))],'dots',(10,6)[d],uv=lambda u,v:(u,v));b.M=b.stack.pop()
  else:b.box((.15,.05,.13),'red',0,Matrix.Translation(c)@T((s*.085,0,0)),1)
 if d<2:b.box((.052,.055,.062),'red',.014,Matrix.Translation(c)@T((0,-.012,0),s=k),1)
def collar(b,d):
 # a collar without a shirt
 b.bone='chest'
 if d<2:
  b.lathe([(.128,-.018),(.136,.0),(.126,.040),(.112,.045)],'trim',(18,10)[d],T((0,-.070,1.232),(8,0,0)),cap=False)
  for s in(-1,1):b.prism([(0,0),(s*.115,.005),(s*.070,-.075)],.012,'trim','trim',.003 if d==0 else 0,Matrix.Translation(V((s*.012,-.216,1.240)))@T(r=(-14,0,0))@frame(X,Z,-Y))
def permit(b,d,p,ang,k=1,where='pelvis',tilt=0):
 # the permit. He has only read the first line
 b.bone=where;w,h=.088*k,.110*k;b.prism([(-w,-h),(w,-h),(w,h),(-w,h)],.010,'permit','trim',0,Matrix.Translation(V(p))@T(r=(tilt,0,ang[0]))@frame(X,Z,-Y)@T(r=(0,0,ang[1])),art=('permit',-w,-h,w,h),back=True)
RIBS={'pelvis':1},{'pelvis':.45,'spine':.55},{'spine':1}
def trunks(b,d,belt=True):
 # up to the ribs, with a yellow belt that does nothing
 n=(22,11,8,6)[d];b.loft([((0,-.002+dy,z),X*rx,Y*ry) for z,rx,ry,dy in((.735,.192,.152,0),(.835,.196,.160,-.004),(.945,.200,.166,-.012),(1.035,.206,.170,-.024))][(0 if d<2 else 1):],'trunks',n,cap=False,ws=[RIBS[0],RIBS[0],RIBS[1],RIBS[2]][(0 if d<2 else 1):],uv=lambda u,v:(u,v))
 if not belt:return
 b.loft([((0,-.024,z),X*r,Y*q) for z,r,q in((1.020,.205,.169),(1.024,.220,.184),(1.062,.222,.186),(1.068,.198,.160))][:: 1 if d<2 else 2],'trim',n,ws=[RIBS[2]]*(4 if d<2 else 2),cap=False)
 if d<2:   # the bow of the drawstring
  b.bone='spine'
  for s in(-1,1):b.tube([(0,-.212,1.042),(s*.050,-.232,1.066),(s*.066,-.234,1.040),(0,-.214,1.036)],.0085,'red',(6,4)[d],sm=(2,1)[d]);b.tube([(0,-.214,1.038),(s*.022,-.226,.995),(s*.030,-.222,.955)],.0085,'red',(6,4)[d],ends=d==0)
def waistcoat(b,d):
 # Sunday best for the saloon. Dark brown, golden buttons and a watch chain
 n=(24,12,8,6)[d];rows=((.905,.212,.180,-.010),(.97,.214,.186,-.016),(1.07,.222,.190,-.028),(1.165,.230,.180,-.050),(1.225,.200,.166,-.054),(1.268,.140,.128,-.064));w=[RIBS[0],RIBS[1],RIBS[2]]+[{'chest':1}]*3
 b.loft([((0,y,z),X*r,Y*q) for z,r,q,y in rows],'cloth',n,cap=False,ws=w)
 if d<2:
  for s in(-1,1):b.tube([(s*.105,-.195,1.225),(s*.066,-.226,1.13),(s*.010,-.226,1.02)],[(.030,.012),(.036,.013),(.010,.010)],'trim',(6,4)[d],up=Y,ws=['chest','chest','spine'],sm=(2,0)[d])
  for i in range(3):z=.99-.048*i;b.ball((0,-.206,z),(.016,.010,.016),'gold',7,4) if d==0 else 0
  b.bone='spine';b.tube([(.012,-.214,.985),(.070,-.226,.925),(.150,-.180,.965)],.0085,'gold',(5,4)[d],sm=(3,1)[d])
  b.bone='chest';b.prism(star(.050,.5),.014,'badge','gold',0,Matrix.Translation(V((.135,-.198,1.135)))@T(r=(0,0,30))@frame(X,Z,-Y),art=('badge',-.056,-.056,.056,.056))
def raincoat(b,d):
 # the bank's cloth again, as a raincoat, and yellow rubber boots
 n=(24,12,8,6)[d];rows=((.500,.330,.290,.0),(.60,.300,.262,0),(.735,.262,.216,0),(.86,.232,.190,-.006),(1.00,.224,.188,-.018),(1.13,.236,.184,-.046),(1.225,.200,.154,-.060),(1.275,.118,.108,-.068))
 if d>1:rows=rows[::2]+rows[-1:]
 def weight(z):
  if z>1.08:return {'chest':1}
  if z>.95:return {'spine':1}
  return {'pelvis':1}
 v0=len(b.v);b.loft([((0,y,z),X*r,Y*q) for z,r,q,y in rows],'trunks',n,cap=False,ws=[weight(z) for z,*_ in rows],uv=lambda u,v:(u,v))
 for i in range(v0,len(b.v)):   # the skirt follows both legs a little
  p=b.v[i]
  if p.z<.74:k=.55*(1-smoothstep(.50,.74,p.z));s=smoothstep(-.16,.16,p.x);b.w[i]={'pelvis':1-k,'thigh.L':k*s,'thigh.R':k*(1-s)}
 if d==0:b.loft([((0,0,z),X*r,Y*q) for z,r,q in((.492,.326,.286),(.498,.340,.300),(.525,.336,.296),(.530,.318,.278))],'trim',n,cap=False,ws=[{'pelvis':.45,'thigh.L':.275,'thigh.R':.275}]*4)
 if d<2:
  b.bone='pelvis';b.tube([(.0,-.196,.86),(0,-.224,.73),(.0,-.272,.60),(0,-.302,.505)],[(.026,.010)]*4,'trim',4,up=Y);b.bone='chest'
  for z,y in((1.06,-.232),(.96,-.216),(.86,-.206),(.74,-.226),(.62,-.268))[::1+d]:b.bone='chest' if z>1.05 else 'spine' if z>.95 else 'pelvis';b.ball((0,y-.008,z),(.022,.012,.022),'gold',8 if d==0 else 5,4 if d==0 else 3)
  b.bone='chest'
 for s,k in((-1,'R'),(1,'L')):
  S_,E_,W_=ARM.data.bones['upperarm.'+k].head_local,ARM.data.bones['forearm.'+k].head_local,ARM.data.bones['forearm.'+k].tail_local;u,f='upperarm.'+k,'forearm.'+k
  P=[S_+V((-s*.07,0,.010)),S_.lerp(E_,.30),S_.lerp(E_,.80),E_,E_.lerp(W_,.25),E_.lerp(W_,.70)];b.tube(P,[.082,.100,.088,.086,.086,.100],'cloth',(12,7,5,4)[d],ws=[{'clavicle.'+k:.6,'chest':.4},u,u,{u:.5,f:.5},f,f],up=X)
  b.bone={'clavicle.'+k:.75,'chest':.25};b.ball(S_+V((-s*.035,-.004,.010)),(.128,.112,.098),'cloth',(12,7,5,4)[d],(7,4,3,3)[d],rot=(0,s*24,0)) if d<3 else 0
  if d==0:v=(W_-E_).normalized();b.bone=f;b.lathe([(.092,-.015),(.110,-.008),(.110,.030),(.080,.034)],'trim',12,aim(E_.lerp(W_,.66),v),cap=False)
  K,A1,F1=ARM.data.bones['calf.'+k].head_local,ARM.data.bones['foot.'+k].head_local,ARM.data.bones['foot.'+k].tail_local;c,q='calf.'+k,'foot.'+k;top=K.lerp(A1,.38)
  m=(14,7,6,4)[d];b.tube([top,top.lerp(A1,.5),A1+V((0,.0,-.0)),V((A1.x,A1.y+.005,.045))],[.118,.106,.102,.108],'rubber',m,up=Y,ws=[c,c,{c:.5,q:.5},q])
  v=(F1-A1);v.z=0;v.normalize();b.bone=q;b.on(frame(v.cross(Z),v,Z,V((A1.x,A1.y,0)))) ;b.loft([(V((0,-.095,.075)),X*.070,Z*.060),(V((0,.02,.085)),X*.108,Z*.080),(V((0,.16,.082)),X*.128,Z*.078),(V((0,.28,.070)),X*.112,Z*.062),(V((0,.335,.055)),X*.050,Z*.030)],'rubber',(12,7,6,4)[d]);b.M=b.stack.pop()
  if d<2:b.bone=c;b.lathe([(.108,-.02),(.132,-.012),(.132,.022),(.100,.026)][::1 if d==0 else 2],'yellow',m,aim(top,(top-A1).normalized()),cap=False)
def under(o,names):
 # skin that a coat covers anyway would only poke through it
 g={o.vertex_groups[n].index for n in names if n in o.vertex_groups};bm=bmesh.new();bm.from_mesh(o.data);l=bm.verts.layers.deform.active;hid={v for v in bm.verts if sum(w for k,w in v[l].items() if k in g)>.5};F=[f for f in bm.faces if all(v in hid for v in f.verts)];bmesh.ops.delete(bm,geom=F,context='FACES');bm.to_mesh(o.data);bm.free()
def nostrils(o):
 # two small dark bits under the nose. They looked like crumbs on his mustache
 bm=bmesh.new();bm.from_mesh(o.data);seen=set();gone=[]
 for v in bm.verts:
  if v in seen:continue
  part=[v];seen.add(v)
  for x in part:
   for e in x.link_edges:
    y=e.other_vert(x)
    if y not in seen:seen.add(y);part.append(y)
  if all(.012<abs(x.co.x)<.060 and x.co.y<-.36 and 1.425<x.co.z<1.460 for x in part):gone+=part
 bmesh.ops.delete(bm,geom=gone,context='VERTS');bm.to_mesh(o.data);bm.free()
def builder(where,d):
 b=B();bucket(b,d);spade(b,d);face(b,d);drop=['hair','root','gloss','deck','rail','fin','hat','band','metal','trim2']
 if where=='dam':raincoat(b,d);drop+=['sole','strap','trim','torso'];tie(b,d,1.198,-.262,1.05);permit(b,d,(-.150,-.246,.80),(-18,7),1.05,'pelvis',-8)
 elif where=='desert':trunks(b,d,False);waistcoat(b,d);collar(b,d);tie(b,d,1.190,-.252,1.05);permit(b,d,(-.118,-.216,.850),(-24,8),.95)
 else:trunks(b,d);collar(b,d);tie(b,d);permit(b,d,(-.112,-.216,.890),(-22,8),1.0)
 g=b.make('g',None,rig=ARM,sharp=52);o=body('finn','look',drop,d);free_neck(o);nostrils(o)
 if where=='dam':under(o,['upperarm.L','upperarm.R','clavicle.L','clavicle.R'])
 return one('builder_LOD%d'%d,[o,g])
