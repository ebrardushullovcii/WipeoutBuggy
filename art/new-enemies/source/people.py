# The new enemies on the crowd's own body: 21 bones, one picture, four distances. d is the distance, 0 near to 3 far.
import json
ART=os.path.dirname(ROOT);LOOKS=('kip','coco','finn','luna','bo','june')
TILE=dict(coco=(2048,0),finn=(2048,1024),luna=(2048,2048),bo=(2048,3072),june=(0,2048))
KEYS={'hair':(512,768,256,256),'hat':(1536,0,512,512),'deck':(1024,0,512,1024),'root':(1536,640,128,128),'gloss':(1664,640,128,128),'rail':(1536,768,128,128),'fin':(1664,768,128,128),'band':(1664+0,896-0,128,128)}
SWA=['blush','brow','lash','white','root','gloss','trim','trim2','sole','strap','rail','fin','metal','band','flower','dark']
for i_,k_ in enumerate(SWA):KEYS[k_]=(1536+128*(i_%4),512+128*(i_//4),128,128)
def n_(n,d,low=3):return max(low,round(n*(1,.60,.38,.24)[d]))
def start(where='Coast',file='surfers/crowd/surfer-crowd.blend'):
 # the crowd's file with its skeleton and clips. Never saved back
 global ARM,COL
 bpy.ops.wm.open_mainfile(filepath=ART+'/'+file,load_ui=False);ARM=next(o for o in bpy.data.objects if o.type=='ARMATURE');materials(where);COL=bpy.context.scene.collection;s=bpy.context.scene;s.render.fps=30
 for p in ARM.pose.bones:p.rotation_mode='QUATERNION'
 return s
def body(look,region,drop,d):
 # a surfer without hair and board, with his picture moved into ours
 src=bpy.data.objects['surfer-%s_LOD%d'%(look,d)];me=src.data.copy();ob=bpy.data.objects.new('body',me);COL.objects.link(ob);ob.parent=ARM
 for g in src.vertex_groups:ob.vertex_groups.new(name=g.name)
 gi=ob.vertex_groups['board'].index if 'board' in ob.vertex_groups else -1;TX,TY=TILE[look];X0,Y0,_,_=REG[region];bm=bmesh.new();bm.from_mesh(me);uv=bm.loops.layers.uv.active;dl=bm.verts.layers.deform.active;out=[]
 for f in bm.faces:
  L=[((l[uv].uv.x*4096-TX),((1-l[uv].uv.y)*4096-TY)) for l in f.loops];cx,cy=sum(a for a,_ in L)/len(L),sum(b for _,b in L)/len(L);key=next((k for k,(x,y,w,h) in KEYS.items() if x<=cx<x+w and y<=cy<y+h),'')
  if key in drop or all(v[dl].get(gi,0)>.5 for v in f.verts):out.append(f);continue
  for l,(a,b) in zip(f.loops,L):l[uv].uv=((X0+a/2)/2048,1-(Y0+b/2)/2048)
 bmesh.ops.delete(bm,geom=out,context='FACES');bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bm.to_mesh(me);bm.free();me.materials.clear();me.materials.append(MAT['paint']);me.polygons.foreach_set('material_index',[0]*len(me.polygons));me.uv_layers[0].name='UVMap';m=ob.modifiers.new('Rig','ARMATURE');m.object=ARM;return ob
def one(name,obs):
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.hide_set(False);o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=obs[0];o.name=o.data.name=name
 while len(o.modifiers)>1:o.modifiers.remove(o.modifiers[-1])
 return o
GRIP=V((.415,-.300,1.00));LEAN=V((.10,-.03,1)).normalized()       # where the left hand holds the board, and how it leans
def staff(z):return GRIP+LEAN*z
def ringz(b,c,R,r,sw,n,m,sq=1.0,tilt=0):
 M=T(c,(tilt,0,0));b.on(M);b.tube([(R*cos(tau*i/n),R*sq*sin(tau*i/n),0) for i in range(n)],r,sw,m,up=Z,closed=True);b.M=b.stack.pop()
# ---------------------------------------------------------------- rubber surfer
# height, how far forward, radius, thickness, colour, bone. Wide at the bottom like a stacking toy
RINGS=[(.485,-.02,.440,.140,'ringa','pelvis'),(.715,-.01,.385,.128,'ringb','pelvis'),(.925,-.015,.320,.112,'ringa','spine'),(1.105,-.045,.262,.094,'ringb','chest')]
def buoy(b,c,d,R=.375,r=.130):
 # the biggest ring he has stands upright on top of all the others, red and white like on every pier. You see it from 50 m
 n=(32,16,12,8)[d];P=[(R*cos(tau*(i+.5)/n),0,R*sin(tau*(i+.5)/n)) for i in range(n)];b.on(T(c,(4,7,0)));b.tube(P,r,[('ringa','ringb')[(i+n//8)*4//n%2] for i in range(n)],(11,7,5,4)[d],up=Y,closed=True)
 if d==0:
  for k in range(4):a=tau*(k+.5)/4;p=V((cos(a),0,sin(a)));t=V((-sin(a),0,cos(a)));b.tube([p*(R+r*.98)-t*.10,p*(R+r*1.25)-t*.05,p*(R+r*1.28)+t*.05,p*(R+r*.98)+t*.10],.012,'rope',5,sm=2)
 b.M=b.stack.pop()
def rubber(d):
 b=B();b.bone='pelvis'
 for z,y,R,r,sw,bn in RINGS:
  b.bone=bn;ringz(b,(0,y,z),R,r,sw,(30,18,10,7)[d],(11,7,4,3)[d],.94)
  if d==0:   # rope loops and a seam, like on a real life ring
   for k in range(4):a=tau*(k+.5)/4;p=V((cos(a),.94*sin(a),0));t=V((-sin(a),.94*cos(a),0));c=V((0,y,z));b.tube([c+p*(R+r*.98)-t*.10,c+p*(R+r*1.25)-t*.05+Z*-.02,c+p*(R+r*1.28)+t*.05+Z*-.02,c+p*(R+r*.98)+t*.10],.012,'rope',5,sm=2)
 # valve with a plug at the front of the widest white one, and two repairs
 b.bone='pelvis'
 if d<3:p=V((.20,-.475,.70));dr=V((.42,-1,.12)).normalized();b.lathe([(.040,-.01),(.034,.028),(.030,.052),(.044,.056),(.046,.082),(.030,.092),(0,.092)],['ringb','ringb','ringb','yellow','yellow','yellow'],n_(12,d,5),aim(p,dr))
 if d==0:
  for p,dr,s in((V((-.27,-.44,.50)),V((-.52,-1,.05)),.13),(V((.30,.27,.94)),V((.9,.8,.1)),.10)):b.prism([(-s/2,-s*.36),(s/2,-s*.36),(s/2,s*.36),(-s/2,s*.36)],.012,'patch','cream',.004,aim(p,dr)@T(r=(0,0,24)),art=('patch',-s/2,-s*.36,s/2,s*.36))
 # swimming cap with a small ring on top, goggles, nose clip
 b.bone='head';H=V((0,-.062,1.61));b.ball(H+V((0,.015,.02)),(.300,.292,.300),'cap',n_(20,d,6),n_(11,d,4),z0=.47 if d<3 else .5)
 # and the rest of his collection on top of it, so that you see him above the others
 for k,(z,R,r) in enumerate(((1.885,.185,.086),(2.035,.168,.082),(2.180,.150,.078))):ringz(b,(.012*(k%2)-.006*k,-.045+.012*(k%3),z),R,r,('ringb','ringa')[k%2],(16,10,6,5)[d],(8,5,4,3)[d],1,(3,-4,4)[k])
 buoy(b,V((0,-.040,2.725)),d)
 if d<2:b.tube([(.292*sin(t),-.062-.283*cos(t),1.60+.020*cos(t)) for t in(tau*i/20 for i in range(20))],.016,'ringb',5,up=Z,closed=True)
 for s in(-1,1):
  if d<2:
   c=V((s*.118,-.352,1.735));dr=V((s*.36,-1,.42))
   b.ring((0,0,0),(.082,.066),.019,'yellow',n_(16,d,6),n_(6,d,4),M=aim(c,dr));b.ball(c-dr.normalized()*.012,(.076,.030,.060),'glass',n_(12,d,5),n_(6,d,3),rot=(-18,0,s*19))
 if d==2:b.box((.36,.05,.10),'yellow',0,T((0,-.36,1.735),(-18,0,0)),1)
 if d<2:b.tube([(-.040,-.385,1.735),(.040,-.385,1.735)],.013,'yellow',5);[b.tube([(s*.190,-.300,1.735),(s*.275,-.18,1.735),(s*.300,.0,1.73),(s*.24,.16,1.72),(0,.245,1.72)],[(.018,.007)]*5,'yellow',5,up=Z) for s in(-1,1)]
 # an air pump instead of a board. He always leaks a bit
 b.bone='board';M=aim(staff(-.80),LEAN,-Y);b.on(M);b.lathe([(.075,.0),(.075,.03),(.058,.045),(.058,.98),(.066,1.0),(.066,1.04),(.030,1.05)],['dark','dark','yellow','dark','dark','dark'],n_(16,d,5)) if d<2 else b.lathe([(.065,0),(.065,1.03)],'yellow',(5,3)[d-2])
 if d<3:b.lathe([(.0595,.38),(.0595,.62)],'ringa',n_(16,d,5),cap=False);b.box((.30,.10,.022),'dark',.008,T((0,0,.012)),1)
 b.tube([(0,0,1.02),(0,0,1.36)],.017,'steel',n_(8,d,4));b.tube([(-.165,0,1.37),(.165,0,1.37)],.030,'dark',n_(10,d,4),ends=d<2)
 if d<2:b.tube([(.06,0,.10),(.16,-.02,.06),(.20,-.03,.30),(.15,-.05,.55),(.09,-.05,.62)],.014,'rubber',6,sm=2 if d==0 else 0,ends=True)
 b.M=b.stack.pop();g=b.make('g',None,rig=ARM,sharp=60)
 return one('surfer-rubber_LOD%d'%d,[body('luna','look1',('hair','root','gloss','deck','rail','fin','hat','band'),d),g])
# ---------------------------------------------------------------- the leader
CH=dict(at=V((0,.62,1.60)),k=.60)     # the chest on his back: middle of its bottom, and its size against the real one
def leader(d):
 b=B();b.bone='head'
 # newspaper hat, sat on more than once
 for M,h in((T((0,-.060,1.86),(-7,0,3)),.34),):
  b.on(M);w,dp=.40,.27
  P=lambda x,y,z:b.vt((x,y,z));v0,f0=len(b.v),len(b.f);A_=[P(-w,0,.02),P(0,-dp,-.035),P(w,0,.02),P(0,dp,-.035)];T_=[P(-.20,0,h*.80),P(0,0,h),P(.20,0,h*.80)]
  U=lambda x,z:(.5+x/.86,(z+.035)/(h+.05))
  for i,j,s in((0,1,-1),(1,2,-1),(2,3,1),(3,0,1)):
   q=[A_[i],A_[j]]+([T_[2],T_[1]] if A_[j]==A_[2] or A_[i]==A_[2] else [T_[1],T_[0]]);c=[(b.stack and b.M.inverted()@b.v[k]) for k in q];b.fc(q,'paper',[U(p.x*(1 if s<0 else -1),p.z) for p in c])
  b.close(v0,f0)
  if d<3:
   for s in(-1,1):   # the brim, folded up
    q=[V((-w*1.02,s*.02,-.02)),V((0,s*dp*1.06,-.085)),V((w*1.02,s*.02,-.02)),V((w*.86,s*.050,.085)),V((0,s*dp*1.10,.060)),V((-w*.86,s*.050,.085))];i=[b.vt(p) for p in q];v0,f0=0,len(b.f)
    for t in((0,1,4,5),(1,2,3,4)):b.fc([i[k] for k in t],'paper',[(.5+q[k].x/.9,.02+(q[k].z+.085)*3) for k in t])
    b.close(i[0],f0,V((0,s,0)))
  b.M=b.stack.pop()
 # epaulettes: kitchen sponges with fringe. Medals: bottle caps. A sash that used to be a towel
 for s,n in((-1,'R'),(1,'L')):
  b.bone='clavicle.'+n;M=T((s*.235,-.045,1.265),(0,s*16,0));b.box((.235,.215,.050),'sponge',.012 if d<2 else 0,M@T((0,0,.024)),1);b.box((.235,.215,.022),'scour',.004 if d<2 else 0,M@T((0,0,-.012)),1)
  if d==0:
   for k in range(7):a=radians(-80+160*k/6);p=M@V((s*(.085+.06*cos(a)),.105*sin(a),-.01));b.tube([p,p+V((s*.018*cos(a),.018*sin(a),-.075))],[.013,.017],'gold',5,ends=True)
  elif d<3:b.box((.075,.20,.07),'gold',0,M@T((s*.115,0,-.045)),1)
 b.bone='chest'
 if d<3:
  P_=[(.165,-.090,1.235),(.085,-.205,1.150),(-.01,-.190,1.020),(-.115,-.150,.900),(-.170,-.040,.850)];b.tube(P_,[(.050,.010)]*5,'coral',n_(6,d,4),up=Y,sm=2 if d==0 else 1,ws=['chest','chest',{'chest':.5,'spine':.5},'spine','pelvis']);b.tube([(.165,-.09,1.235),(.12,.06,1.20),(-.02,.12,1.05),(-.17,.05,.86)],[(.050,.010)]*4,'coral',4,up=Y,ws=['chest','chest','spine','pelvis'])
  for x,z,a,r in((-.125,1.13,'capA',.052),(-.060,1.055,'capB',.046),(-.155,1.035,'capB',.044)) if d<2 else ((-.115,1.09,'capA',.075),):
   p=V((x,-.198+abs(x)*.22,z));b.lathe([(r,-.012),(r*1.06,.0),(r*.92,.014)],'steel',n_(14,d,6),aim(p,(x*1.4,-1,.12)));b.disc(p+V((0,-.016,0)),(x*1.4,-1,.12),r*.90,a,n_(14,d,6))
 # number one. Nobody asked
 b.bone='hand.R';F=T((-.480,-.420,1.270),(-14,-8,-14));b.on(F)
 if d<3:
  b.prism([(-.150,-.10),(.150,-.10),(.165,.12),(.105,.20),(.075,.205),(.075,.47),(.040,.520),(-.010,.520),(-.045,.47),(-.045,.21),(-.150,.16),(-.215,.13),(-.235,.06),(-.165,.02)],.115,'foam','foamdk',.022 if d<2 else 0,frame(X,Z,-Y));
  if d<2:b.disc((-.0,-.0585,.055),(0,-1,0),.080,'one',n_(16,d,6));b.disc((-.0,.0585,.055),(0,1,0),.080,'one',n_(16,d,6));[b.tube([(x,-.062,.16),(x,-.062,.05)],.006,'foamdk',4) for x in(.10,-.09)] if d==0 else 0
 else:b.box((.29,.12,.28),'foam',0,T((0,0,.05)),1);b.box((.13,.11,.33),'foam',0,T((.015,0,.34)),1)
 b.M=b.stack.pop()
 # his flag, so that nobody has to ask
 b.bone='board';b.tube([staff(-.78),staff(1.98)],.022 if d<3 else .03,'wood',n_(8,d,3),ends=d<2);t=staff(1.60);w,h=.66,.495;n=n_(8,d,2);b.on(Matrix.Translation(t))
 if d<3:b.ball(staff(2.02)-t,(.045,.045,.045),'gold',n_(10,d,5),n_(7,d,3));b.tube([V((-.40,0,.27)),V((.40,0,.27))],.016,'wood',n_(6,d,4),ends=d<2)
 for s in(-1,1):
  v0,f0=len(b.v),len(b.f);G=[[b.vt((w*(i/n-.5)*(1.12),.030*sin(i/n*7+j*.8)+s*-.008,h*(j/2-.5)*1.04)) for i in range(n+1)] for j in range(3)]
  for j in range(2):
   for i in range(n):u0,u1=i/n,(i+1)/n;u0,u1=(u0,u1) if s>0 else (1-u0,1-u1);b.fc([G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]],'boss',[(u0,j/2),(u1,j/2),(u1,(j+1)/2),(u0,(j+1)/2)])
  b.close(v0,f0,-Y*s)
 b.M=b.stack.pop()
 # a deckchair frame carries the chest
 b.bone='chest'
 if d<3:
  for s in(-1,1):b.tube([(s*.21,.13,.80),(s*.22,.19,1.25),(s*.30,.34,1.585)],.022,'wood',n_(7,d,4),sm=1,ends=d<2);b.tube([(s*.22,.17,.95),(s*.34,.86,1.575)],.018,'wood',n_(6,d,3));b.tube([(s*.150,.110,.90),(s*.170,-.105,1.02),(s*.150,-.115,1.17),(s*.150,.06,1.265),(s*.18,.17,1.24)],[(.026,.010)]*5,'navy',n_(5,d,3),up=Y,sm=1 if d<2 else 0)
  for y,z in((.36,1.575),(.84,1.575)):b.tube([(-.42,y,z),(.42,y,z)],.022,'wood',n_(7,d,4),ends=d<2)
  # what the chest has to say about this. Hangs behind him, where he can't see it
  if d<2:
   for s in(-1,1):b.tube([(s*.17,.865,1.565),(s*.19,.885,1.47)],.007,'rope',4)
   b.on(T((0,.89,1.315),(4,0,0)));b.prism([(-.27,-.17),(.27,-.16),(.265,.175),(-.265,.165)],.014,'help','card',.004 if d==0 else 0,frame(-X,Z,Y)@T(r=(0,0,-4)),art=('help',-.27,-.17,.27,.17));b.M=b.stack.pop()
 g=b.make('g',None,rig=ARM,sharp=50)
 return one('surfer-leader_LOD%d'%d,[body('finn','look2',('deck','rail','fin'),d),g])
# ---------------------------------------------------------------- toughness you can see
A_,CY_,CZ_,H_=.277,-.095,1.235,.535
def hp(x,y,v):return V((A_*x,CY_+A_*y,CZ_+H_*v))       # head space, like in the crowd's people.py
# cooking pots: height of the rim, radius, height, how far back, sideways tilt. Hair and hats differ, so every head gets its own size
POTS={'coast':dict(kip=(1.735,.372,.33,-.055,4),coco=(1.930,.352,.30,-.010,-9),finn=(1.740,.358,.46,-.045,-3),luna=(1.735,.382,.27,-.045,-4),bo=(1.830,.352,.30,-.050,6),june=(1.800,.352,.42,-.050,5)),
 'desert':dict(kip=(1.850,.352,.29,-.055,4),coco=(2.030,.335,.36,.010,-9),finn=(1.850,.362,.38,-.045,-3),luna=(1.850,.372,.36,-.045,-4),bo=(1.830,.352,.30,-.050,6),june=(1.860,.352,.38,-.050,5))}
def noodle(b,P,d,r=.080):
 # a fat pool noodle in neon and black, seven broad stripes that you can still see at 50 m. Farther away it gets a little fatter
 P=[V(p) for p in P];q=catmull(P,(3,2,2,1)[d]);m=len(q);b.tube(q,r*(1,1,1.2,1.4)[d],['neon' if (i*7//max(m-1,1))%2==0 else 'navy' for i in range(m)],n_(9,d,4),up=X)
 if d==0:
  for e,f in((0,1),(-1,-2)):v=(q[e]-q[f]).normalized();b.disc(q[e]+v*.004,v,.030,'navy',8)
def mitt(b,p,v,s,d):
 # an oven mitt pulled over the tip of a noodle, like a raised fist. The kitchen was open anyway
 k=1.12 if d==3 else 1;b.on(aim(V(p)-V(v).normalized()*.10,V(v).normalized(),-Y)@T(s=(k,k,k)) if d==3 else aim(V(p)-V(v).normalized()*.10,V(v).normalized(),-Y))
 b.lathe([(.112,0),(.125,.03),(.120,.075)],'cream',n_(14,d,5),T(s=(1,1,1)),cap=False) if d<3 else 0
 b.ball((0,0,.235),(.180,.120,.215),'mitt',n_(12,d,6),n_(8,d,4));b.ball((-s*.185,0,.185),(.075,.075,.125),'mitt',n_(8,d,4),n_(6,d,3),rot=(0,-s*38,0)) if d<3 else 0
 b.M=b.stack.pop()
def pennant(b,c,d):
 # the flag that worried mothers put on bikes, so that everybody sees the child. Neon with a black border, on both sides
 for s,h,sw in((1,.030,'navy'),(.68,.052,'neon')):
  x0=.05+(1-s)*.20;b.prism([(x0,-.29*s),(x0+.80*s,0),(x0,.29*s)],h,sw,None,0,Matrix.Translation(c)@T(r=(0,-6,0))@frame(X,Z,-Y))
def wings(b,d):
 # water wings, two fat chambers on each upper arm
 for s,n in((-1,'R'),(1,'L')):
  S_,E_=ARM.data.bones['upperarm.'+n].head_local,ARM.data.bones['upperarm.'+n].tail_local;b.bone='upperarm.'+n;v=(E_-S_).normalized();M=aim(S_.lerp(E_,.30),v,Y);l=(E_-S_).length
  if d<3:b.lathe([(.082,-.075),(.135,-.070),(.172,-.030),(.166,.022),(.140,.045),(.166,.068),(.170,.118),(.132,.155),(.082,.158)],['neon','neon','neon','neondk','neondk','neon','neon','neon'],n_(13,d,6),M,cap=False)
  else:b.lathe([(.05,-.08),(.180,.0),(.175,.10),(.05,.16)],'neon',5,M)
  if d==0:b.lathe([(.018,0),(.016,.03),(.022,.034),(.0,.045)],'navy',8,M@T((.160,0,-.005),(0,80,0)))
def tough(step,look,where,d):
 b=B();wings(b,d);b.bone='chest'
 if step==1:
  noodle(b,[(.04,.235,.90),(.060,.360,1.30),(.050,.505,1.75),(.015,.535,2.35),(-.060,.525,2.98)],d);pennant(b,V((-.030,.527,2.74)),d)
  # one more across the chest, like a cartridge belt
  P=[(.205,-.02,1.255),(.13,-.215,1.150),(-.02,-.225,1.000),(-.175,-.120,.855),(-.205,.02,.815),(-.12,.155,.860),(.05,.165,1.02),(.175,.105,1.19)];W_=['chest','chest','spine','pelvis','pelvis','spine','chest','chest'];k=2 if d==0 else 1
  if d<3:q=catmull([V(p) for p in P],k,True);b.tube(q,.047,[('navy' if (i*8//len(q))%4==3 else 'neon') for i in range(len(q))],n_(9,d,4),closed=True,ws=[W_[i//k] for i in range(len(q))],up=Y)
 else:
  for s in(-1,1):noodle(b,[(s*.085,.235,.90),(s*.15,.360,1.30),(s*.255,.490,1.80),(s*.375,.510,2.30),(s*.500,.510,2.74)],d);mitt(b,(s*.500,.510,2.74),(s*.27,0,1),s,d)
  # a barbecue grate for a breastplate
  nx,nz=(6,3) if d<2 else (2,1);fy=lambda x,z:-.262+.55*x*x+.10*(z-1.0)
  for bk in((1,0) if d<3 else (1,)):
   v0,f0=len(b.v),len(b.f);G=[[b.vt((x*(1.0 if z>.95 else .92),fy(x,z)+(.012 if not bk else 0),z),{'chest':1} if z>1.02 else {'chest':.5,'spine':.5} if z>.90 else {'spine':1}) for x in(.205*(2*i/nx-1) for i in range(nx+1))] for z in(.855+.325*j/nz for j in range(nz+1))]
   for j in range(nz):
    for i in range(nx):b.fc([G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]],'grate' if bk else 'dark',[(i/nx,j/nz),((i+1)/nx,j/nz),((i+1)/nx,(j+1)/nz),(i/nx,(j+1)/nz)])
   b.close(v0,f0,-Y if bk else Y)
  if d<2:
   for s in(-1,1):b.tube([(s*.165,-.235,1.165),(s*.150,-.09,1.268),(s*.130,.09,1.20)],[(.020,.007)]*3,'navy',4,sm=2-d,up=Y)
  # boogie boards for shin guards
  for s,n in((-1,'R'),(1,'L')):
   K,F=ARM.data.bones['calf.'+n].head_local,ARM.data.bones['calf.'+n].tail_local;b.bone='calf.'+n;o=V((s*.020,-.100,0));A0,A1=K.lerp(F,.02)+o+Z*.02,K.lerp(F,.86)+o;P=[A0,A0.lerp(A1,.3),A0.lerp(A1,.75),A1];b.tube(P,[(.052,.018),(.098,.026),(.092,.026),(.060,.018)] if d<3 else [(.09,.03)]*4,['board1','board2','board1','board1'],n_(9,d,4),up=X,sm=2 if d==0 else 0)
   if d<2:
    for t in(.25,.70):c=K.lerp(F,t)+V((0,-.01,0));b.tube([c+V((.085*sin(a),-.095*cos(a),0)) for a in(tau*i/12 for i in range(9))],[(.013,.006)]*9,'navy',4,up=Z,closed=True)
  # the pot, and a face that means it
  b.bone='head';z,r,h,y,tl=POTS[where][look];M=T((0,y,z),(-9,tl,0));b.on(M);b.lathe([(r*.965,.010),(r*1.045,.0),(r*1.055,.022),(r*1.0,.030),(r*.995,h*.55),(r*.93,h*.88),(r*.70,h),(0,h*1.015)] if d<2 else [(r*1.05,.0),(r*.98,h*.8),(0,h)] if d==3 else [(r*1.05,0),(r*1.0,h*.6),(r*.75,h),(0,h)],'steel',n_(20,d,7),cap=False)
  if d<2:b.lathe([(r*.96,.012),(r*.95,h*.5),(0,h*.6)],'dark',n_(14,d,8),cap=False)
  for s in(-1,1):
   if d<3:b.tube([(s*r*.96,-.085,h*.42),(s*(r+.085),-.075,h*.42),(s*(r+.095),.075,h*.42),(s*r*.96,.085,h*.42)],.021,'rubber',n_(8,d,4),sm=2-min(d,2),ends=d==0)
   else:b.box((.10,.17,.05),'rubber',0,T((s*(r+.04),0,h*.42)),1)
  if d==0:
   for s in(-1,1):[b.ball((s*r*.99,q*.085,h*.42),(.016,.022,.022),'dark',6,4) for q in(-1,1)]
   b.ball((r*.55,-r*.72,h*.66),(.055,.02,.045),'dark',8,4) if 0 else None
  b.M=b.stack.pop()
  if d<3:
   for s in(-1,1):b.tube([hp(s*x,y_,v) for x,y_,v in((.055,-1.02,.655),(.26,-1.05,.715),(.50,-.965,.805),(.76,-.74,.875))],[(.030,.022),(.046,.028),(.044,.026),(.010,.010)],'brow',n_(9,d,4),up=Z,sm=2 if d==0 else 0)
  if d<2:
   for s in(-1,1):
    for k in(0,1):b.tube([hp(s*(.50+.0*k),-.90-.02*k,.370-.075*k),hp(s*.66,-.795,.395-.075*k),hp(s*.80,-.640,.425-.075*k)],[(.013,.006),(.015,.007),(.011,.005)],'zinc',5,up=Z,sm=1)
 return b.make('tough%d%s_LOD%d'%(step,'-'+look if step==2 else '',d),None,rig=ARM,sharp=50)
def loose():
 # what floats in the whirlpool when Gurgle has washed it off. No skeleton, the origin is the middle of each piece
 out=[];b=B();b.lathe([(.36,-.14),(.385,-.15),(.39,-.13),(.372,-.12),(.37,.06),(.34,.15),(.26,.18),(0,.185)],'steel',16,cap=False);b.lathe([(.36,-.14),(.35,.05),(0,.12)],'dark',12,cap=False)
 for s in(-1,1):b.tube([(s*.36,-.085,0),(s*.455,-.075,0),(s*.465,.075,0),(s*.36,.085,0)],.021,'rubber',6,sm=1)
 out.append(b.make('loose_pot',None));b=B();noodle(b,[(-.85,0,0),(-.3,.05,.03),(.35,-.05,.03),(.85,.05,0)],1);out.append(b.make('loose_noodle',None));b=B();mitt(b,(0,0,-.10),(0,0,1),1,1);out.append(b.make('loose_mitt',None));b=B()
 b.lathe([(.082,-.115),(.135,-.110),(.172,-.070),(.166,-.018),(.140,.005),(.166,.028),(.170,.078),(.132,.115),(.082,.118)],['neon','neon','neon','neondk','neondk','neon','neon','neon'],12,frame(Y,Z,X),cap=False);out.append(b.make('loose_wing',None));b=B()
 b.box((.41,.02,.325),'dark',.006,None,1);b.prism([(-.2,-.16),(.2,-.16),(.2,.16),(-.2,.16)],.004,'grate','dark',0,T((0,-.013,0))@frame(X,Z,-Y),art=('grate',-.2,-.16,.2,.16));out.append(b.make('loose_grate',None));return out
