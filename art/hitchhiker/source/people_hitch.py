# The hitchhiker: the crowd's body with a foam thumb, a plunger, a sign and far too much luggage. d is the distance, 0 near to 3 far. MAP is Coast, Desert or Dam
WRIST=V((-.469,-.351,1.126));HERO=Matrix(((0,0,-1),(0,-1,0),(-1,0,0)))       # turns the hand so that a thumb that hangs outwards at rest points up, fingers to the side
def hitch_body(d):
 # Luna's body with this folder's picture. The right hand and the left foot make room for foam and boot
 src=bpy.data.objects['surfer-luna_LOD%d'%d];me=src.data.copy();ob=bpy.data.objects.new('body',me);COL.objects.link(ob);ob.parent=ARM
 for g in src.vertex_groups:ob.vertex_groups.new(name=g.name)
 G={g.name:g.index for g in ob.vertex_groups};TX,TY=TILE['luna'];drop=('hair','root','gloss','deck','rail','fin','hat','band','flower');bm=bmesh.new();bm.from_mesh(me);uv=bm.loops.layers.uv.active;dl=bm.verts.layers.deform.active;out=[]
 top=lambda v:max(v[dl].items(),key=lambda x:x[1])[0]
 for f in bm.faces:
  L=[((l[uv].uv.x*4096-TX),((1-l[uv].uv.y)*4096-TY)) for l in f.loops];cx,cy=sum(a for a,_ in L)/len(L),sum(b for _,b in L)/len(L);key=next((k for k,(x,y,w,h) in KEYS.items() if x<=cx<x+w and y<=cy<y+h),'');b={top(v) for v in f.verts}
  if key in drop or b=={G.get('board',-1)} or b<={G['hand.R']} or b<={G['foot.L']} or d<3 and MAP=='Dam' and b<={G['spine']}:out.append(f);continue
  for l,(a,c) in zip(f.loops,L):
   if a<1024 or cx<1024:X0,Y0,q=0,0,1
   else:X0,Y0,q=1024-768,-256,.5       # small colours, at half size
   l[uv].uv=((X0+a*q)/2048,1-(Y0+c*q)/2048)
 bmesh.ops.delete(bm,geom=out,context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(me);bm.free();me.materials.clear();me.materials.append(MAT['paint']);me.polygons.foreach_set('material_index',[0]*len(me.polygons));me.uv_layers[0].name='UVMap';m=ob.modifiers.new('Rig','ARMATURE');m.object=ARM;return ob
def k_(d,*v):return v[min(d,len(v)-1)]
# ---------------------------------------------------------------- the thumb
def thumb(b,d):
 # cut out of thick foam: fist, four rolled fingers, a cuff and one enormous thumb. f along the fingers, t up the thumb, front is -Y
 b.bone='hand.R';b.on(Matrix.Translation(WRIST)@(HERO.transposed()@Matrix(((-1,0,0),(0,1,0),(0,0,1)))@Matrix(((-1,0,0),(0,1,0),(0,0,1)))).to_4x4())
 # in here x is to the hero's side (fingers -X), z up
 O=[(.10,-.20),(.14,-.10),(.14,.12),(.02,.19),(-.075,.26),(-.120,.40),(-.125,.60),(-.145,.74),(-.215,.815),(-.305,.80),(-.365,.72),(-.375,.55),(-.360,.36),(-.375,.27),(-.52,.255),(-.60,.20),(-.60,-.20),(-.53,-.275),(-.12,-.285),(-.02,-.24)]
 th=.30
 if d<2:
  Q=O if d else [tuple(p) for p in catmull([V(p) for p in O],2,True)]
  
  b.prism(Q,th,'foam','foam',.050 if d==0 else .035,frame(X,Z,-Y))
  if d==0:   # the printed line that every foam finger has, front and back
   L=[V((x*.90-.022,0,z*.90+(.02 if z>.3 else 0))) for x,z in Q];[b.tube([p+Y*s*(th/2+.001) for p in L[::1]],(.0105,.006),'foamln',3,closed=True,up=Y) for s in(1,)]
 else:
  if d==2:b.prism([(.13,-.18),(.13,.14),(-.09,.28),(-.14,.72),(-.25,.82),(-.37,.70),(-.37,.27),(-.60,.22),(-.60,-.24),(-.10,-.28)],th,'foam','foamdk',0,frame(X,Z,-Y))
  else:b.box((.70,.32,.52),'foam',0,T((-.24,0,0)),1);b.box((.28,.30,.60),'foam',0,T((-.25,0,.52)),1)
 # rolled fingers on the front
 if d<3:
  for i in range(4):
   z=.195-.128*i;l=(.345,.375,.365,.325)[i];b.tube([(-.625+.02*abs(i-1.3),-.115,z),(-.625+.02*abs(i-1.3)+l,-.185,z)],[(.066,.085),(.066,.075)],'foam',k_(d,10,7,4),ends=d==0,up=Y,sm=0)
   if d==0:x0=-.60+.02*abs(i-1.3);b.tube([(x0+.02,-.203,z+.040),(x0+l*.5,-.232,z+.040),(x0+l-.055,-.255,z+.039),(x0+l-.012,-.263,z+.024),(x0+l+.004,-.265,z),(x0+l-.012,-.263,z-.024),(x0+l-.055,-.255,z-.039),(x0+l*.5,-.232,z-.040),(x0+.02,-.203,z-.040)],.0085,'foamln',3,up=Y)
 # the cuff: a fat ring the arm disappears in
 if d<3:b.lathe([(.150,.0),(.185,.02),(.195,.075),(.185,.13),(.150,.15),(.075,.14)] if d<2 else [(.16,0),(.19,.07),(.14,.15)],'foamln' if d==0 else 'foamln',k_(d,18,9,6),aim((.085,0,.0),(1,0,0),Z),cap=d>0)
 b.M=b.stack.pop()
def plunger(b,d,bone,M,r=.135,l=.56):
 # handle down, cup up. Origin where the hand holds it
 b.bone=bone;b.on(M)
 b.tube([(0,0,-.20),(0,0,l-.12)],.020 if d<3 else .03,'wood',k_(d,8,5,4,3),ends=d==0)
 b.lathe([(.030,l-.16),(.046,l-.13),(.050,l-.085),(.085,l-.055),(r*.95,l-.012),(r*1.05,l+.055),(r*.90,l+.060),(r*.55,l-.0),(0,l-.02)] if d==0 else [(.045,l-.14),(.07,l-.07),(r,l+.0),(r*1.04,l+.06),(0,l+.0)] if d==1 else [(.05,l-.12),(r*1.1,l+.05),(0,l+.02)],'cup',k_(d,12,9,6,4))
 b.M=b.stack.pop()
# ---------------------------------------------------------------- head
def head(b,d):
 b.bone='head'
 band=lambda v,x,y,h,sw,n:b.loft([(hp(0,.113,v)+Z*h*q,X*.277*x*k,Y*.277*y*k) for q,k in((-.5,.97),(-.35,1),(.35,1),(.5,.97))],sw,n)
 hat=MAP!='Coast'
 if d<2:
  b.ball(hp(0,.092,.71),(.277*1.075,.277*.95,.277*.80),'hair',k_(d,16,11),k_(d,8,6));band(.800,1.10,1.13,.092,'band',k_(d,22,12))
  if d==0:   # a knot at the side
   k=hp(-.98,.35,.79);b.ball(k,(.034,.040,.036),'band',8,6);b.tube([k,k+V((-.05,.05,-.05)),k+V((-.045,.10,-.14))],[(.030,.008),(.036,.008),(.022,.006)],'band',6);b.tube([k,k+V((-.035,.09,-.02)),k+V((-.09,.15,-.07))],[(.028,.008),(.032,.008),(.020,.006)],'band',6)
  if hat:b.ball(hp(0,-.01,.885),(.277*1.070,.277*1.080,.105),'hair',k_(d,16,9),k_(d,6,4),z0=.42)
  # parted in the middle, two big waves over the band
  if not hat:
   b.ball(hp(0,.12,.99),(.265,.250,.110),'hair',k_(d,16,9),k_(d,7,5))
   L=((.05,.30,.55,.60,.80),(.04,.52,.90,.74,.83),(.02,.70,1.08,.30,.80)) if d==0 else ((.05,.45,.72,.66,.82),)
   for s in(-1,1):
    for i,(x0,x1,x2,y2,v2) in enumerate(L):
     b.tube([hp(s*x0,.16-.12*(2-i),1.17-.02*i),hp(s*(x0+x1)/2,-.60+.30*i,1.13-.03*i),hp(s*x1,-.93+.30*i,1.00-.02*i),hp(s*x2,-y2-.36+.12*i,v2+.055),hp(s*(x2+.05),-y2-.28+.10*i,v2-.035)],[(.040,.026),(.075,.036),(.082,.040),(.058,.030),(.006,.005)],'hair',k_(d,6,5),up=V((s*.5,-1,.6)),sm=2 if d==0 else 1)
  # two braids that hang in front of the shoulders
  for s in(-1,1):
   P=[hp(s*1.06,.02,.50),hp(s*1.16,-.10,.31),hp(s*1.17,-.22,.12),hp(s*1.12,-.34,-.06)]
   if d==0:
    q=catmull(P,2);b.tube([hp(s*.92,.10,.72),hp(s*1.07,.06,.58),P[0]],[.05,.06,.05],'hair',8)
    for i,p in enumerate(q):r=.062-.0028*i;b.ball(p+V((s*(.016 if i%2 else -.016),-.010 if i%2 else .010,0)),(r*1.08,r*.92,r*.84),'hair',7,5,rot=(0,s*(28 if i%2 else -28),0))
    e=q[-1]+V((0,-.004,-.045));b.lathe([(.030,-.014),(.041,-.010),(.041,.010),(.030,.014)],'tie',8,T(e),cap=False);b.tube([e,e+V((s*.012,-.010,-.045)),e+V((s*.030,-.012,-.095))],[(.024,.024),(.044,.036),(.004,.004)],'hair',8,sm=2)
   else:b.tube([hp(s*.95,.10,.70)]+P+[hp(s*1.14,-.36,-.22)],[.05,.062,.060,.056,.046,.012],'hair',5);b.lathe([(.05,-.02),(.05,.02)],'tie',5,T(hp(s*1.12,-.35,-.12)),cap=False)
 else:
  b.ball(hp(0,.10,.80),(.277*1.10,.277*1.02,.277*.86),'hair',k_(d,0,0,9,6),k_(d,0,0,5,3),z0=.40);b.loft([(hp(0,.08,v),X*.277*1.10,Y*.277*1.10) for v in(.735,.85)],'band',k_(d,0,0,9,5),cap=False)
  for s in(-1,1):b.tube([hp(s*1.05,.05,.60),hp(s*1.18,-.10,.25),hp(s*1.12,-.34,-.18)],[.055,.066,.030],'hair',k_(d,0,0,4,3))
 if MAP=='Desert':
  # a cowboy hat, one size too small, held on by a string
  M=T(hp(-.02,.10,.93),(-7,-5,0));b.on(M);n=k_(d,22,12,8,5);W=lambda i,a,c:(a,c)
  b.loft([((0,0,z+0),X*r*1.0,Y*r*ry) for z,r,ry in((.0,.20,.95),(.0,.34,.92),(.018,.425,.90),(.034,.418,.90),(.020,.33,.92),(.022,.215,.95))] if d<2 else [((0,0,0),X*.20,Y*.19),((0,0,.02),X*.42,Y*.38),((0,0,.045),X*.21,Y*.20)],'hat',n,cap=False,ring=None)
  if d<2:   # brim turned up at the sides
   for i in range(len(b.v)-n*6,len(b.v)):q=M.inverted()@b.v[i];q.z+=.55*max(0,abs(q.x)-.22)**1.5*1.6-.18*max(0,abs(q.y)-.22);b.v[i]=M@q
  b.loft([((0,0,.015),X*.222,Y*.212),((0,0,.10),X*.215,Y*.205),((0,0,.21),X*.190,Y*.180),((0,0,.245),X*.140,Y*.135),((0,0,.215),X*.05,Y*.10)] if d<2 else [((0,0,.02),X*.222,Y*.212),((0,0,.23),X*.17,Y*.165)],'hat',k_(d,18,10,7,4))
  if d<3:b.loft([((0,0,.030),X*.228,Y*.218),((0,0,.085),X*.224,Y*.214)],'hatdk',k_(d,18,10,7),cap=False)
  b.M=b.stack.pop()
 if MAP=='Dam':
  # the hood of the raincoat, tied tight, with a peak
  n=k_(d,28,12,8,5);C=hp(0,.12,.66);r=.277
  if d<3:
   rows=[]
   for i in range(k_(d,8,6,4)):
    t=i/(k_(d,8,6,4)-1);a=radians(-6+96*t);rows.append((C+V((0,(-.62+1.75*sin(a)*.98)*r,.03*sin(pi*t)+.02)),X*r*(1.30*cos(a)**.55 if t<1 else 0),Z*r*(1.32*cos(a)**.55 if t<1 else 0)))
   b.loft(rows,'vest',n,cap=False);q=[(c+u*0,u,w) for c,u,w in rows[:1]][0];b.tube([q[0]+q[1]*sin(tau*i/n)+q[2]*cos(tau*i/n) for i in range(n)],.024 if d<2 else .03,'vestdk',k_(d,7,4,3),closed=True,up=Y)
   if d<2:b.prism([(-.27,0),(-.20,-.13),(0,-.17),(.20,-.13),(.27,0)],.022,'vestdk',None,.006 if d==0 else 0,T(C+V((0,-.60*r,1.18*r)),(14,0,0)))
  else:b.ball(C+Y*.03,(.35,.33,.36),'vest',5,4,z0=.2)
# ---------------------------------------------------------------- clothes, sign and boot
TOR=[(.845,.158,.128,0),(.92,.158,.132,-.008),(1.0,.166,.138,-.018),(1.09,.178,.140,-.040),(1.17,.206,.146,-.052),(1.215,.196,.142,-.055)]
def shell(b,rows,gap,sw,n,th=.012,edge=None,ws=None,er=.010):
 # an open jacket: rows (z, half width, half depth, y), open at the front by gap degrees on each side, seen from outside and inside
 a0=radians(gap);A=[a0+(tau-2*a0)*i/n for i in range(n+1)]
 for q,o in((0,1),(1,-1)):
  v0,f0=len(b.v),len(b.f);G=[[b.vt((sin(a)*(rx-q*th),y-cos(a)*(ry-q*th),z),ws(z) if ws else None) for a in A] for z,rx,ry,y in rows]
  for j in range(len(rows)-1):
   for i in range(n):f=[G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]];b.fc(f if o>0 else f[::-1],sw,[(.05+.9*(i+a)/n,.05+.9*(j+c)/(len(rows)-1)) for a,c in((0,0),(1,0),(1,1),(0,1))][::1 if o>0 else -1])
 if edge:
  for i in(0,n):b.tube([(sin(A[i])*rx,y-cos(A[i])*ry,z) for z,rx,ry,y in rows],er,edge,5,ws=[ws(z) for z,*_ in rows] if ws else None,up=X)
def wz(z):t=smoothstep(.86,1.10,z);return {'spine':1-t,'chest':t} if 0<t<1 else {'chest':1} if t>=1 else {'spine':1}
def clothes(b,d):
 if MAP!='Dam':
  if d<3:
   R_=[(z,x+.020,y+.022,c) for z,x,y,c in TOR];R_=R_ if d==0 else R_[::2]+R_[-1:] if d==1 else [R_[0],R_[-1]];shell(b,R_,34 if d<2 else 30,'vest',k_(d,18,9,6),edge='vestdk' if d==0 else None,ws=wz)
  if d==0:
   for s in(-1,1):   # pockets with flaps, and something useful in each of them
    for z,w,h,a in((.925,.095,.085,52),(1.085,.080,.065,50)):
     e=radians(a);rx,ry,y=[interp([(q[0],q[i]) for q in TOR],z) for i in(1,2,3)];p=V((s*sin(e)*(rx+.030),y-cos(e)*(ry+.030),z));n=V((s*sin(e)/rx,-cos(e)/ry,0)).normalized();b.bone=None;M=aim(p,n)
     v0=len(b.v);b.box((w,h,.022),'vestdk',.007,M,1);b.box((w*1.08,h*.40,.030),'vest',.007,M@T((0,h*.36,.002)),1);b.ball(M@V((0,h*.24,.019)),.008,'cream',4,3)
     for i in range(v0,len(b.v)):b.w[i]=wz(z)
   b.bone='chest';b.tube([(-.035,-.222,1.225),(-.10,-.205,1.262),(-.150,-.10,1.290),(-.12,.03,1.300),(0,.075,1.305),(.12,.03,1.300),(.150,-.10,1.290),(.10,-.205,1.262),(.035,-.222,1.225)],[(.020,.030)]*9,'vestdk',6,up=Z,sm=2,ends=True)
 else:
  # raincoat, buttoned wrong
  C=[(.560,.330,.285,0),(.70,.285,.240,0),(.845,.210,.175,0),(1.0,.195,.166,-.018),(1.12,.205,.165,-.045),(1.215,.205,.158,-.055),(1.265,.135,.130,-.062)];C=C if d==0 else [C[0],C[2],C[4],C[6]] if d==1 else [C[0],C[2],C[6]]
  def wc(z):
   if z>=.84:return wz(z) if z>.9 else {'pelvis':.5,'spine':.5}
   return {'pelvis':1}
  v0=len(b.v);b.loft([((0,y,z),X*rx,Y*ry) for z,rx,ry,y in C],'vest',k_(d,20,11,7,5),ws=[wc(z) for z,*_ in C],cap=False)
  for i in range(v0,len(b.v)):   # the skirt of the coat follows the legs a little
   p=b.v[i]
   if p.z<.75:s='L' if p.x>0 else 'R';t=min(.42,abs(p.x)*2.2)*(1 if p.z<.6 else .5);b.w[i]={'pelvis':1-t,'thigh.'+s:t}
  if d<2:
   lo=C[0];b.tube([(lo[1]*sin(tau*i/20),-lo[2]*cos(tau*i/20),lo[0]) for i in range(20)] if d==0 else [(lo[1]*sin(tau*i/11),-lo[2]*cos(tau*i/11),lo[0]) for i in range(11)],.014,'vestdk',k_(d,6,3),closed=True,ws=[{'pelvis':1-min(.42,abs(lo[1]*sin(tau*i/k_(d,20,11)))*2.2),'thigh.'+('L' if sin(tau*i/k_(d,20,11))>0 else 'R'):max(.002,min(.42,abs(lo[1]*sin(tau*i/k_(d,20,11)))*2.2))} for i in range(k_(d,20,11))])
  if d==0:
   for s,n in((-1,'R'),(1,'L')):
    for z in(.80,):b.bone='pelvis';p=V((s*.150,-.165,z));b.box((.10,.085,.02),'vestdk',.006,aim(p,(s*.75,-1,.18)),1)
 # the sign, on a string around the neck. Everybody can read where this is going
 b.bone='chest'
 c=V((0,-.292 if MAP=='Dam' else -.262,.955));tl=T(c,(-7 if MAP!='Dam' else -10,0,0))@T(r=(0,3,0));w,h=.225,.150
 if d<3:b.prism([(-w,-h),(w*.55,-h*1.02),(w,-h*.95),(w*.99,h*.97),(-w*.40,h),(-w*1.01,h*.96)] if d==0 else [(-w,-h),(w,-h),(w,h),(-w,h)],.016,'cream','cream',0,tl@frame(X,Z,-Y),art=('card',-w,-h,w,h),back=False) if 0 else None
 if d<3:
  b.on(tl@frame(X,Z,-Y));pts=[(-w,-h),(w*.55,-h*1.03),(w,-h*.95),(w*.99,h*.97),(-w*.40,h*1.02),(-w*1.01,h*.96)] if d==0 else [(-w,-h),(w,-h),(w,h),(-w,h)];b.prism(pts,.016,'rope','rope',0,None,art=('card',-w,-h,w,h));b.M=b.stack.pop()
 else:
  v0,f0=len(b.v),len(b.f);b.on(tl);q=[b.vt((x*w*1.2,0,z*h*1.2)) for x,z in((-1,-1),(1,-1),(1,1),(-1,1))];b.fc(q,'card',[(0,0),(1,0),(1,1),(0,1)]);b.close(v0,f0,-Y);b.M=b.stack.pop()
 if d<2:
  for s in(-1,1):p=tl@V((s*w*.80,.0,h*.90));b.tube([p,V((s*.150,-.235,1.180)),V((s*.125,-.13,1.285)),V((0,.052,1.318))][:4 if d==0 else 3],.0075 if d==0 else .010,'rope',k_(d,5,3),sm=2 if d==0 else 0)
def boot(b,d):
 # one hiking boot. The other foot wears a flip-flop
 b.bone='foot.L';A=V((.202,.024,0));dr=V((.257-.202,-.253-.024,0)).normalized();M=Matrix.Translation(A)@frame(V((-dr.y,dr.x,0)),-dr,Z).to_3x3().to_4x4();b.on(M)      # toes to -Y in here
 if d<3:
  O=[(.080,.085),(.092,-.02),(.098,-.17),(.075,-.265),(0,-.300),(-.075,-.265),(-.092,-.17),(-.082,-.02),(-.074,.085),(-.03,.125),(.035,.125)];b.prism(O if d<2 else O[::2],.050,'bootdk',None,.010 if d==0 else 0,T((0,0,.027)))
  b.ball((0,-.175,.052),(.090,.118,.105),'boot',k_(d,11,7,5),k_(d,6,4,3),z0=.42);b.ball((0,-.02,.060),(.080,.125,.120),'boot',k_(d,11,7,5),k_(d,6,4,3),z0=.42)
 else:b.box((.18,.38,.14),'boot',0,T((0,-.09,.07)),1)
 if d==0:
  for i in range(3):y,z=-.135+.050*i,.150+.022*i;b.tube([(-.055,y+.012,z-.022),(0,y,z+.010),(.055,y+.012,z-.022)],.0085,'rope',4,sm=2)
  for s in(-1,1):b.tube([(0,-.035,.205),(s*.050,-.065,.235),(s*.075,-.050,.200),(s*.010,-.035,.200)],.0075,'rope',4,sm=2)
 b.M=b.stack.pop();b.bone='calf.L';K,F=ARM.data.bones['calf.L'].head_local,ARM.data.bones['calf.L'].tail_local
 r=[(.080,K.lerp(F,1.0)+Z*.015),(.088,K.lerp(F,.78)),(.092,K.lerp(F,.62))]
 b.loft([(p,X*q,Y*q*1.08) for q,p in r],'boot',k_(d,14,8,5,4),cap=False)
 if d<2:b.tube([K.lerp(F,.60)+V((.090*cos(tau*i/12),.097*sin(tau*i/12),0)) for i in range(12)] if d==0 else [K.lerp(F,.60)+V((.090*cos(tau*i/6),.097*sin(tau*i/6),0)) for i in range(6)],.020,'bootdk',k_(d,6,4),up=Z,closed=True)
 if d<3:
  b.loft([(K.lerp(F,.62),X*.082,Y*.086),(K.lerp(F,.46),X*.090,Y*.092),(K.lerp(F,.42),X*.074,Y*.076)],'sock',k_(d,12,7,5),cap=False)
 # a sock in the flip-flop. Somebody had to
 if d<2:
  b.bone='calf.R';K,F=ARM.data.bones['calf.R'].head_local,ARM.data.bones['calf.R'].tail_local;b.loft([(K.lerp(F,.98),X*.068,Y*.074),(K.lerp(F,.72),X*.072,Y*.076),(K.lerp(F,.56),X*.082,Y*.086),(K.lerp(F,.52),X*.068,Y*.070)],'sock',k_(d,12,6),cap=False)
 if MAP=='Desert' and d<3:
  # he sat down without looking
  b.bone='pelvis';c=V((-.075,.185,.735));M=aim(c,(-.18,1,.25));b.on(M);b.ball((0,0,.045),(.070,.085,.075),'cactus',k_(d,10,6,5),k_(d,7,4,3));b.ball((.055,.055,.085),(.036,.045,.040),'cactus',7,5) if d<2 else 0
  if d==0:
   for i in range(16):z=1-2*(i+.5)/22;a=i*2.4;s=sqrt(1-z*z);p=V((s*cos(a),s*sin(a),z));q=V((p.x*.070,p.y*.085,.045+p.z*.075));b.tube([q,q+p*.035],[.0045,.0006],'cream',3,cap=False)
  b.M=b.stack.pop()
# ---------------------------------------------------------------- luggage
def croc(b,d,M):
 # stuffed, and in better shape than anyone here. Wears the sunglasses that are missing on his face
 b.on(M);n,l=k_(d,12,7,5,4),k_(d,8,5,4,3)
 b.ball((0,0,.17),(.175,.150,.205),'scales',n,k_(d,7,5,4,3))
 if d<2:b.ball((0,-.045,.165),(.125,.120,.165),'crocbl',k_(d,10,6),k_(d,7,5))
 H=V((0,-.04,.445));b.ball(H,(.165,.150,.120),'croc',n,l)
 b.loft([(H+V((0,-.06,.005)),X*.140,Z*.085),(H+V((0,-.20,.000)),X*.118,Z*.066),(H+V((0,-.34,.004)),X*.112,Z*.060),(H+V((0,-.415,.010)),X*.085,Z*.042)] if d<3 else [(H,X*.14,Z*.09),(H+V((0,-.41,0)),X*.10,Z*.06)],'croc',n)
 if d<3:b.loft([(H+V((0,-.06,-.085)),X*.125,Z*.042),(H+V((0,-.22,-.080)),X*.100,Z*.034),(H+V((0,-.37,-.066)),X*.090,Z*.030),(H+V((0,-.395,-.060)),X*.05,Z*.016)],'crocbl' if d else 'croc',k_(d,10,6,4))
 if d==0:
  for s in(-1,1):
   for i in range(5):y=-.14-.058*i;b.tube([H+V((s*(.128-.006*i),y,-.028)),H+V((s*(.134-.006*i),y-.004,-.078))],[.018,.002],'tooth',4,cap=False)
   b.ball(H+V((s*.045,-.385,.058)),(.026,.024,.020),'croc',7,5)
 for s in(-1,1):
  if d<3:b.ball(H+V((s*.080,-.035,.110)),(.062,.060,.062),'croc',k_(d,9,6,4),k_(d,6,4,3))
  if d<2:   # the sunglasses
   c=H+V((s*.080,-.105,.110));b.prism([(.078*cos(t)*(1.0),.060*sin(t)*(1 if sin(t)<0 else .82)) for t in(tau*i/k_(d,14,8) for i in range(k_(d,14,8)))],.022,'ink','frame',0,T(c)@frame(X,Z,-Y));
   if d==0:b.tube([c+V((.084*cos(t),-.006,.066*sin(t)*(1 if sin(t)<0 else .82))) for t in(tau*i/14 for i in range(14))],.013,'frame',5,closed=True,up=Y);b.tube([c+V((s*.080,0,.030)),H+V((s*.170,.03,.115))],.010,'frame',4)
  elif d==2:b.box((.15,.03,.11),'ink',0,T(H+V((s*.080,-.11,.110))),1)
  # arms and legs, soft and tired
  if d<3:
   b.tube([(s*.140,-.03,.270),(s*.235,-.095,.200),(s*.235,-.150,.105)],[.048,.046,.052],'croc',k_(d,7,5,3),sm=2 if d==0 else 0,ends=d==0);b.tube([(s*.095,-.03,.055),(s*.140,-.17,.040),(s*.150,-.265,.030)],[.062,.058,.050],'croc',k_(d,8,5,3),ends=d==0)
   if d==0:b.ball((s*.150,-.300,.045),(.052,.030,.070),'crocbl',8,6)
 if d==0:b.tube([H+V((-.078,-.115,.135)),H+V((.078,-.115,.135))],.010,'frame',4)
 b.tube([(0,.10,.10),(.03,.24,.03),(.07,.30,-.16),(.04,.30,-.36),(-.05,.29,-.50)] if d<2 else [(0,.10,.10),(.06,.30,-.10),(-.03,.30,-.48)],[.115,.090,.070,.046,.008] if d<2 else [.11,.08,.02],'scales',k_(d,8,5,4,3),sm=2 if d==0 else 0)
 if d<2:
  for i in range(k_(d,4,2)):p=[(0,.150,.330),(0,.170,.220),(.03,.27,.06),(.07,.36,-.10)][i*k_(d,1,2)];b.tube([p,V(p)+V((0,.065,.050))],[(.012,.045),(.004,.004)],'crocdk',4,up=Z)
  if d==0:b.box((.070,.012,.060),'patchB',.004,T((-.045,-.166,.115),(6,0,12)),1)
 b.M=b.stack.pop()
def duck(b,d,M):
 # only wanted to see the dam
 b.on(M);b.tube([(0,.05,-.10),(0,.02,.12),(0,-.02,.26)],[.095,.085,.10],'duck',k_(d,12,7,5,4),sm=2 if d==0 else 0);b.ball((0,-.03,.37),(.185,.180,.170),'duck',k_(d,14,8,6,4),k_(d,9,6,4,3))
 b.loft([((0,-.17,.345),X*.095,Z*.040),((0,-.27,.335),X*.110,Z*.026),((0,-.335,.345),X*.080,Z*.014)] if d<3 else [((0,-.14,.345),X*.10,Z*.05),((0,-.34,.34),X*.08,Z*.02)],'beak',k_(d,12,7,5,4))
 for s in(-1,1):
  if d<3:b.ball((s*.080,-.165,.430),(.052,.030,.062),'eyew',k_(d,10,6,4),k_(d,7,4,3))
  if d<2:b.ball((s*.072,-.192,.428),(.026,.014,.034),'ink',k_(d,8,5),k_(d,5,4))
  elif d==2:b.box((.055,.03,.07),'ink',0,T((s*.074,-.190,.428)),1)
 if d<2:b.tube([(0,.0,.53),(.02,.03,.60),(.07,.02,.62)],[.030,.022,.004],'duck',k_(d,7,4),sm=2 if d==0 else 0)
 # the sunglasses have moved in with him
 if d<2:
  for s in(-1,1):b.prism([(.070*cos(t),.054*sin(t)) for t in(tau*i/k_(d,12,7) for i in range(k_(d,12,7)))],.020,'ink','frame',0,T((s*.080,-.115,.555),(-58,0,0))@frame(X,Z,-Y))
  if d==0:b.tube([(-.06,-.12,.56),(.06,-.12,.56)],.010,'frame',4)
 b.M=b.stack.pop()
def buckle(b,p,n,s=1):b.on(aim(p,n));b.box((.062*s,.050*s,.016),'steel',.005,None,1);b.box((.034*s,.024*s,.020),'strap',0,None,1);b.M=b.stack.pop()
def pack(b,d):
 b.bone='board';c=T((0,.36,1.20),(3,0,0))
 if MAP=='Dam':
  # a leather trunk for the bottom, because the drowned hotel had some
  b.box((.70,.36,.72),'pack',.045 if d<2 else 0,T((0,.375,1.17),(2,0,0)),k_(d,2,1))
  if d<3:
   for x in(-.20,.20):b.box((.065,.385,.745),'strap',.008 if d==0 else 0,T((x,.375,1.17),(2,0,0)),1)
  if d<2:
   for x in(-.31,.31):
    for z in(.86,1.48):b.box((.10,.375,.10),'packlt',.012,T((x,.375+.0*z,z),(2,0,0)),1)
 else:
  b.box((.66,.34,.78),'pack',.105 if d==0 else .07 if d==1 else 0,T((0,.375,1.20),(2,0,0)),k_(d,4,1))
  if d<3:b.box((.68,.36,.20),'packdk',.075 if d==0 else 0,T((0,.385,1.545),(4,0,0)),k_(d,3,1));b.box((.40,.13,.34),'packlt',.045 if d==0 else 0,T((0,.585,1.06),(2,0,0)),k_(d,2,1))
  if d<2:
   for s in(-1,1):b.box((.12,.24,.34),'packlt',.035 if d==0 else 0,T((s*.375,.385,1.05),(0,s*3,0)),2 if d==0 else 1);b.box((.055,.020,.44),'strap',0,T((s*.20,.562,1.36),(2,0,0)),1)
  if d==0:
   for s in(-1,1):buckle(b,(s*.20,.578,1.32),(0,1,.02));b.box((.135,.255,.09),'packdk',.02,T((s*.378,.385,1.215),(0,s*3,0)),1)
   b.box((.42,.145,.12),'packdk',.03,T((0,.588,1.225),(2,0,0)),2);b.prism([(.080*cos(tau*i/16),.080*sin(tau*i/16)) for i in range(16)],.012,'patchA','cream',0,T((0,.656,1.05))@frame(-X,Z,Y),art=('patchA',-.081,-.081,.081,.081))
 # what he wants, for everybody behind him
 if d<3:
  s=(.31,.155) if d<2 else (.34,.17);M=T((0,.672 if MAP!='Dam' else .60,1.405 if MAP!='Dam' else 1.24),(3 if MAP!='Dam' else 2,0,0))@T(r=(0,-3,0));b.on(M@frame(-X,Z,Y));b.prism([(-s[0],-s[1]),(s[0],-s[1]),(s[0],s[1]),(-s[0],s[1])],.016,'rope','rope',0,None,art=('tank',-s[0],-s[1],s[0],s[1]));b.M=b.stack.pop()
  if d==0 and MAP!='Dam':[b.tube([M@V((q*.25,.004,.145)),V((q*.24,.600,1.625)),V((q*.23,.52,1.66))],.0085,'rope',4) for q in(-1,1)]
 # straps over the shoulders
 if d<3:
  for s in(-1,1):b.tube([(s*.150,.200,1.36),(s*.158,.06,1.292),(s*.160,-.10,1.262),(s*.165,-.212,1.13),(s*.180,-.170,.98),(s*.200,.02,.92),(s*.190,.21,.93)] if d<2 else [(s*.15,.20,1.34),(s*.16,-.12,1.27),(s*.17,-.21,1.05),(s*.20,.21,.93)],[(.034,.013)]*(7 if d<2 else 4),'strap' if MAP!='Dam' else 'packlt',k_(d,6,4,3),up=Y,sm=2 if d==0 else 0)
 # sleeping mat, across, wider than any door
 z=1.80 if MAP!='Dam' else 1.70;L=.56;b.on(T((.03,.385,z),(0,-4,3)));n=k_(d,16,9,6,4);r=.170
 b.tube([(-L,0,0),(L,0,0)],r,'roll',n,up=Z,uv=lambda u,v:(u,v),cap=False)
 for s in(-1,1):b.disc((s*L,0,0),(s,0,0),r,'spiral',n,bulge=.012 if d==0 else 0)
 if d<2:[b.lathe([(r*1.0,-.025),(r*1.055,-.020),(r*1.055,.020),(r*1.0,.025)],'strap',n,aim((x,0,0),X),cap=False) for x in(-.27,.27)]
 b.M=b.stack.pop()
 # on top of that: the tent, or water for a whole school class, or a suitcase
 if MAP=='Coast':
  # a tent that never fitted into its sack again
  b.on(T((-.01,.40,2.135),(4,5,-7)));n=k_(d,14,8,6,4);F=[(-.47,.105),(-.435,.085),(-.40,.06),(-.375,.115),(-.27,.180),(-.17,.158),(-.02,.196),(.13,.160),(.24,.182),(.335,.140),(.375,.05)] if d==0 else [(-.47,.10),(-.40,.055),(-.29,.175),(.05,.185),(.30,.165),(.375,.05)] if d==1 else [(-.45,.08),(-.28,.18),(.28,.18),(.37,.06)]
  b.loft([((x,.012*sin(9*x),.012*cos(13*x)),Y*r,Z*r*.97) for x,r in F],'tent',n,ring=(lambda i,a,c:(a*(1+.05*sin(5*atan2(a,c)+i*1.7)),c*(1+.05*sin(5*atan2(a,c)+i*1.7)))) if d<2 else None)
  if d<2:
   [b.lathe([(.166,-.022),(.176,-.018),(.176,.018),(.166,.022)],'tentdk',n,aim((x,0,0),X),cap=False) for x in(-.17,.13)];b.ring((-.40,0,0),.066,.013,'rope',k_(d,9,5),k_(d,4,3),aim((0,0,0),X)@T((0,0,-.40)) if 0 else None) if 0 else None
   for y,z,l,g in((.05,.05,.58,5),(-.03,.07,.52,-4),(.01,-.06,.55,1))[:k_(d,3,2)]:b.on(T((.34,y,z),(0,90+g,g)));b.tube([(0,0,0),(0,0,l-.30)],.020,'wood',k_(d,6,3));b.tube([(0,0,l-.30),(0,0,l-.27)],.025,'steel',k_(d,6,3)) if d==0 else None;b.M=b.stack.pop()
  if d==0:b.tube([V((-.40,.066*sin(tau*i/9),.066*cos(tau*i/9))) for i in range(9)],.013,'rope',4,closed=True,up=X);b.tube([(-.40,-.066,0),(-.44,-.13,-.06),(-.43,-.15,-.17)],.010,'rope',4,sm=1)
  b.M=b.stack.pop();croc(b,d,T((-.02,.40,2.285),(-4,-6,-6))@Matrix.Scale(1.38,4))
 if MAP=='Desert':
  b.on(T((-.03,.40,1.955),(-2,5,0)));b.lathe([(.16,0),(.205,.02),(.210,.07),(.196,.10),(.210,.13),(.210,.28),(.196,.31),(.210,.34),(.210,.50),(.18,.575),(.085,.62),(.075,.665)] if d==0 else [(.20,0),(.215,.25),(.20,.52),(.08,.62)] if d<3 else [(.21,0),(.20,.6)],'bottle',k_(d,18,10,6,4))
  if d<3:b.lathe([(.085,.655),(.100,.665),(.100,.715),(.085,.725),(0,.725)],'packdk',k_(d,14,8,5))
  if d<2:b.tube([(.20,0,.44),(.30,0,.42),(.30,0,.20),(.20,0,.18)],.022,'bottle',k_(d,7,4),sm=2 if d==0 else 0)
  b.M=b.stack.pop();croc(b,d,T((-.02,.405,2.625),(-4,-6,-6))@Matrix.Scale(1.12,4))
 if MAP=='Dam':
  M=T((-.02,.385,2.125),(0,4,5));b.on(M);b.box((.80,.27,.50),'pack' if d==3 else 'packlt',.035 if d<2 else 0,None,k_(d,2,1))
  if d<3:
   for y in(-1,1):b.prism([(-.365,-.215),(.365,-.215),(.365,.215),(-.365,.215)],.010,'case','case',0,T((0,y*.136,0))@frame(X*-y,Z,Y*y),art=('case',-.365,-.215,.365,.215))
  if d<2:b.tube([(-.10,0,.25),(-.09,0,.31),(.09,0,.31),(.10,0,.25)],.016,'strap',k_(d,6,4))
  b.M=b.stack.pop();b.box((.60,.25,.03),'packlt',.008 if d==0 else 0,T((-.02,.52,2.50),(62,4,5)),1);duck(b,d,T((-.04,.370,2.42),(-4,-6,-8)))
 # frying pan at the side, and a mug that swings
 if d<3:
  b.on(T((-.455,.40,1.40),(0,10,0)));b.lathe([(0,-.012),(.150,-.012),(.185,.045),(.175,.045),(.145,.0),(0,.0)] if d<2 else [(0,-.01),(.18,.03),(0,.02)],'pan',k_(d,16,9,6),frame(Y,Z,X)@T((-.02,-.10,-.0),(0,180,0)));b.tube([(0,-.02,.08),(0,-.02,.36)],[(.022,.012)]*2,'wood',k_(d,7,4,3),up=X,ends=d==0);b.M=b.stack.pop()
 if d<2:
  b.on(T((.475,.33,1.38),(8,-10,0)));b.lathe([(.060,0),(.066,.01),(.070,.125),(.074,.13),(.064,.13),(.060,.02),(0,.02)],'steel',k_(d,11,7));b.tube([(.066,0,.105),(.115,0,.100),(.112,0,.035),(.066,0,.030)],.010,'steel',k_(d,6,3),sm=2 if d==0 else 0);b.M=b.stack.pop()
 # the spare plunger, for the other hand
 if d<3:plunger(b,d,'board',T((.440,.44,1.42),(4,13,0)),.125,.52)
def cull(o):
 if os.getenv('NOCULL'):return o
 # throws away faces that other parts on the same bone hide from every side: the back of the head under the hair, the foot in the boot, the pack behind its pockets
 from mathutils.bvhtree import BVHTree
 me=o.data;bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();dl=bm.verts.layers.deform.active;N={g.index:g.name for g in o.vertex_groups};G={}
 for f in bm.faces:
  k=None
  for v in f.verts:
   t=max(v[dl].items(),key=lambda x:x[1]);k=t[0] if t[1]>.97 and k in(None,t[0]) else -1
   if k==-1:break
  if k!=-1:G.setdefault(k,[]).append(f)
 D=[];m=90
 for i in range(m):z=1-(i+.5)/m;a=i*2.39996;q=sqrt(1-z*z);D.append(V((q*cos(a),q*sin(a),z)))
 out=[]
 for k,F in G.items():
  P=[v.co.copy() for v in bm.verts];tr=BVHTree.FromPolygons(P,[[v.index for v in f.verts] for f in F]);NR=[f.normal.copy() for f in F]
  for f in F:
   n=f.normal
   if f.calc_area()<1e-9:continue
   R_=Z.rotation_difference(n).to_matrix();c=f.calc_center_median();seen=False
   for p in [c]+[c.lerp(v.co,.9) for v in f.verts]+[c.lerp((f.verts[i].co+f.verts[i-1].co)/2,.9) for i in range(len(f.verts))]:
    p=p+n*.0006
    for q in D:
     w=R_@q;s_=p.copy();ok=True
     for _ in range(12):
      h=tr.ray_cast(s_,w)
      if h[0] is None:break
      if NR[h[2]].dot(w)>0:ok=False;break
      s_=h[0]+w*1e-4
     if ok:seen=True;break
    if seen:break
   if not seen:out.append(f)
 bmesh.ops.delete(bm,geom=out,context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(me);bm.free();return o
def hitchhiker(d):
 b=B();thumb(b,d);plunger(b,d,'hand.L',aim(staff(0),LEAN,-Y));head(b,d);clothes(b,d);boot(b,d);pack(b,d);g=b.make('g',None,rig=ARM,sharp=50);return cull(one('surfer-hitchhiker_LOD%d'%d,[hitch_body(d),g]))
def light():
 # the lightest crowd body without its board: finds the ground quickly
 o=bpy.data.objects['surfer-luna_LOD3'];o=o.copy();o.data=o.data.copy();bpy.context.scene.collection.objects.link(o);bm=bmesh.new();bm.from_mesh(o.data);dl=bm.verts.layers.deform.active;gb=o.vertex_groups['board'].index;bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[dl].get(gb,0)>.5],context='VERTS');bm.to_mesh(o.data);bm.free();o.hide_viewport=False;o.hide_set(False);return o
