# Ghost cars. What is a ghost? Somebody under a bed sheet. So your car's ghosts are cars under bed sheets, and somebody has to do the ironing.
def bend(p,k):return p
def ironing():
 # origin: middle of the base. The ghost looks towards -Y. He is ironing the hem of the sheet he is wearing
 root=empty('IroningBoard');bones={'root':((0,0,0),(0,0,.1),None),'body':((0,.13,.30),(0,.13,.62),'root'),'head':((0,.12,.62),(0,.12,.95),'body'),'hem.1':((0,.03,.50),(0,-.06,.515),'body'),'hem.2':((0,-.10,.515),(0,-.20,.46),'root'),'tail':((0,.24,.34),(0,.30,.16),'body'),'cap':((0,.15,.93),(0,.22,1.02),'head'),'brow':((0,-.02,.86),(0,-.07,.86),'head'),'iron':((-.17,-.05,.52),(-.17,-.05,.66),'root'),'steam':((-.17,-.05,.62),(-.17,-.05,.80),'root')}
 AR={-1:(V((-.150,.105,.640)),V((-.235,.040,.660)),V((-.175,-.040,.655))),1:(V((.150,.105,.640)),V((.225,.030,.600)),V((.170,-.060,.540)))}
 for s,n in((-1,'R'),(1,'L')):bones['up.'+n]=(AR[s][0],AR[s][1],'body');bones['lo.'+n]=(AR[s][1],AR[s][2],'up.'+n)
 rig=armature('Ironing_Rig',bones,root);b=B();b.bone='root'
 # ---- ironing board on crossed legs, with one burn mark from the last customer
 out=[(-.40,-.085),(.18,-.105),(.32,-.080),(.40,-.030),(.415,0),(.40,.030),(.32,.080),(.18,.105),(-.40,.085)]
 b.prism(out,.036,'boardcover','cream',.010,T((0,-.05,.482)),art=('boardcover',-.42,-.12,.43,.12));b.tube([(x,y-.05,.466) for x,y in out],.010,'steel',6,closed=True,up=Z)
 for s in(-1,1):
  b.tube([(s*.27,-.05+s*.045,.462),(-s*.24,-.05+s*.045,.030)],.013,'chrome',8,ends=True);b.tube([(-s*.24,-.155,.022),(-s*.24,.055,.022)],.014,'steel',8,ends=True)
  for y in(-.160,.060):b.ball((-s*.24,y,.022),.019,'coral',8,5)
 b.ball((.015,-.05,.246),(.018,.062,.018),'brass',8,5)
 # his own hem lies across the board
 # ---- the ghost: a sheet with a face, a sleeping cap and clothes pegs
 b.bone='body';n=24
 def fold(i,k):return 1+k*(.5+.5*cos(i*tau/n*6))-k*.5
 rows=[];q=[(.94,.050,0,'head'),(.925,.095,0,'head'),(.88,.138,0,'head'),(.80,.160,0,'head'),(.70,.158,.01,'head'),(.62,.158,.04,'body'),(.52,.172,.10,'body'),(.42,.186,.18,'body'),(.30,.196,.26,'body'),(.20,.200,.34,'body')]
 top=b.vt((0,.120,.950),{'head':1});G=[]
 for z,r,k,w in q:G.append([b.vt((r*fold(i,k)*sin(tau*i/n),.125-r*.88*fold(i,k)*cos(tau*i/n),z+(.022*cos(i*tau/n*6) if z<.25 else 0)),{'head':1} if z>.72 else {'head':.5,'body':.5} if z>.66 else {'body':1}) for i in range(n)])
 for i in range(n):
  b.fc([top,G[0][i],G[0][(i+1)%n]],'ghost',[(.5,.9)]*3)
  for j in range(len(G)-1):v=1-(j+.0)/(len(G));v2=1-(j+1)/len(G);b.fc([G[j][i],G[j+1][i],G[j+1][(i+1)%n],G[j][(i+1)%n]],'ghost',[(i/n,.15+.8*v),(i/n,.15+.8*v2),((i+1)/n,.15+.8*v2),((i+1)/n,.15+.8*v)])
 b.close(0 if 0 else b.v.index(b.v[top]),0) if 0 else None
 # hem pulled over the board: from his belly across the cover, hanging down in front
 P=[(.050,.600,'body'),(-.010,.560,'hem.1'),(-.060,.522,'hem.1'),(-.110,.512,'hem.2'),(-.158,.508,'hem.2'),(-.186,.480,'hem.2'),(-.190,.400,'hem.2'),(-.196,.330,'hem.2')];g=[]
 for i,(y,z,w) in enumerate(P):hw=.085+.075*min(1,i/3);g.append([b.vt((x*hw+.02,y+(.012*cos(x*7) if i>4 else 0),z+(.007*abs(sin(x*3+1)) if 0<i<5 else 0)-(.018*cos(x*6) if i==7 else 0)),{w:1}) for x in(-1,-.66,-.33,0,.33,.66,1)])
 for j in range(len(g)-1):
  for i in range(6):b.fc([g[j][i],g[j+1][i],g[j+1][i+1],g[j][i+1]],'ghost',[(i/6,1-j/8),(i/6,1-(j+1)/8),((i+1)/6,1-(j+1)/8),((i+1)/6,1-j/8)])
 v1=len(b.v);f1=len(b.f);h=[[b.vt(b.v[k]+V((0,.006 if j>4 else 0,-.008 if j<=4 else 0)),{P[j][2]:1}) for k in r] for j,r in enumerate(g)]
 for j in range(len(g)-1):
  for i in range(6):b.fc([h[j][i],h[j][i+1],h[j+1][i+1],h[j+1][i]],'ghostdk',[(.5,.5)]*4)
 b.tube([b.v[k]+V((0,-.004,0)) for k in g[-1]],.0065,'ghostdk',5,ends=True)
 # little tail behind
 b.bone='tail';b.tube([(0,.24,.30),(0,.31,.19),(.02,.36,.15),(.05,.375,.19)],[(.10,.06),(.07,.045),(.04,.03),(.006,.006)],'ghost',10,sm=2,ends=True)
 # face: two holes cut with kitchen scissors, one a little too big, tongue out because he is concentrating
 b.bone='head';fy=lambda x,z:.125-.88*sqrt(max(0,.160**2-x*x))*(1 if z<.84 else .93)
 for s,rx,rz in((-1,.036,.052),(1,.041,.060)):
  x=s*.060;z=.815;d=V((s*.34,-1,.06 if 1 else 0));b.disc((x,fy(x,z)-.004,z),d,(rx,rz),'xblack',16,bulge=.007);b.ball((x-.008+s*.004,fy(x,z)-.013,z+.018),(.010,.005,.013),'white',7,4);b.ball((x+.014,fy(x,z)-.011,z-.018),(.0055,.004,.006),'white',6,4)
  for k in range(7):a=tau*k/7+.3;p=V((x+rx*1.25*cos(a),0,z+rz*1.22*sin(a)));p.y=fy(p.x,p.z)-.002;q2=V((x+rx*1.55*cos(a+.12),0,z+rz*1.45*sin(a+.12)));q2.y=fy(q2.x,q2.z)-.002;b.tube([p,q2],.0032,'ghostdk',4)
  b.ball((s*.112,fy(s*.112,.755)-.0,.757),(.022,.010,.014),'pink',8,4) if 0 else None
 b.disc((.0,fy(0,.735)-.005,.735),(0,-1,0),(.026,.017),'xblack',14,bulge=.004);b.ball((.016,fy(0,.735)-.012,.726),(.014,.010,.018),'tongue',8,5)
 b.bone='brow'
 for s in(-1,1):b.tube([(s*.030,fy(.03,.885)-.012,.886),(s*.062,fy(.06,.892)-.012,.900),(s*.098,fy(.098,.885)-.008,.888)],[(.006,.007),(.008,.010),(.003,.004)],'ghostdk',6,sm=2,ends=True)
 b.bone='cap';b.lathe([(.108,-.030),(.118,-.012),(.114,.014),(.098,.022)],'coral',18,T((0,.135,.905),(-14,0,0)));b.tube([(0,.138,.915),(.015,.160,.985),(.080,.190,1.015),(.150,.205,.965)],[(.098,.090),(.070,.064),(.040,.036),(.016,.015)],['stripes']*4,14,sm=3,ends=True);b.ball((.165,.208,.935),(.030,.030,.030),'white',10,6)
 # a patch and two pegs
 b.bone='body';b.box((.060,.006,.058),'five',.0,T((-.098,-.022,.440),(0,0,-28)),1) if 0 else b.disc((-.105,-.030,.555) if 0 else (.110,-.028,.440),(.55,-1,.0),.036,'five',14,bulge=.003)
 # ---- arms, no hands, just corners of the sheet
 for s,n_ in((-1,'R'),(1,'L')):
  S,E,H=AR[s];b.bone='up.'+n_;b.tube([S-(E-S)*.25,S,E],[(.050,.060),(.052,.060),(.042,.046)],'ghost',10,ends=True);b.bone='lo.'+n_;b.tube([E,H],[(.042,.046),(.036,.032)],'ghost',10,ends=True);b.ball(H,(.042,.040,.034),'ghost',10,6)
 # ---- iron, with a face plate that glows
 b.bone='iron';o=V((-.170,-.050,.512));b.prism([(0,-.092),(.034,-.055),(.050,.010),(.050,.068),(-.050,.068),(-.050,.010),(-.034,-.055)],.018,'chrome',None,.004,T(o));b.prism([(0,-.078),(.030,-.045),(.043,.010),(.043,.060),(-.043,.060),(-.043,.010),(-.030,-.045)],.046,'red',None,.014,T(o+V((0,0,.028))));b.tube([o+V((0,-.040,.044)),o+V((0,-.034,.105)),o+V((0,.030,.112)),o+V((0,.052,.046))],[.013,.015,.015,.013],'ink',8,sm=2,ends=True)
 b.ball(o+V((0,-.046,.054)),(.012,.012,.008),'gold',8,5);b.tube([o+V((0,.066,.050)),o+V((-.03,.14,.05)),o+V((-.10,.15,-.03)),o+V((-.13,.08,-.20)),(-.24,.0,.09)],.006,'ink',5,sm=3,ends=True)
 b.bone='steam';puff(b,[(o.x-.02,o.y-.085,.565,.026),(o.x+.030,o.y-.090,.600,.036),(o.x-.040,o.y-.080,.645,.044),(o.x+.012,o.y-.07,.700,.036),(o.x-.02,o.y-.06,.745,.022)],'ghost',8,5)
 b.make('Ironing_Mesh',None,rig=rig,sharp=62)
 # ---- laundry basket: one folded sheet for each ghost on the road
 b=B();c=V((.175,-.095,0));bs=T(c+V((0,0,.012)))
 b.on(bs);b.loft([((0,0,z),X*(.125+.03*z/.17),Y*(.085+.02*z/.17)) for z in(0,.085,.17)],'basket',20,k=.7,cap=False,uv=lambda u,v:(u,v*.55+.2));b.loft([((0,0,.006),X*.12,Y*.08),((0,0,.012),X*.12,Y*.08)],'wood',20,k=.7);b.tube([(.156*copysign(abs(sin(t))**.7,sin(t)),-.106*copysign(abs(cos(t))**.7,cos(t)),.172) for t in(tau*i/28 for i in range(28))],.012,'wood',6,up=Z,closed=True)
 for s in(-1,1):b.tube([(s*.150,-.035,.172),(s*.180,-.030,.205),(s*.180,.030,.205),(s*.150,.035,.172)],.009,'wood',6,sm=2,ends=True)
 b.M=b.stack.pop();b.make('Basket',root)
 for i in range(3):
  b=B();b.on(T(c+V((.0,0,.120+.062*i)),(0,0,(4,-5,7)[i])));sw=('ghost','cream','stripes')[i]
  b.box((.225,.150,.056),sw,.022,None,2);b.tube([(-.10,-.077,0),(.10,-.077,0)],.0035,'ghostdk',4);b.M=b.stack.pop();b.make('Fold_%d'%(i+1),root)
 b=B();b.mat='sheet'
 empty('Ghost_Spot',root,(0,.12,.80))
 C=V((0,.13,.30));N=V((0,.125,.66))
 def pose_(bd=(0,0,0),bob=0,sq=1,hd=(0,0,0),ir=0,lift=0,rol=0,st=0,cap=0,brow=0,tail=0,hem=0,hr=None,hl=None,jump=0):
  D={'root':I4};D['body']=Matrix.Translation(C+V((0,0,bob+jump)))@(E3(*bd).to_4x4()@Matrix.Diagonal((1/sq**.5,1/sq**.5,sq,1)))@Matrix.Translation(-C);D['head']=D['body']@about(N,E3(*hd));D['cap']=D['head']@about((0,.14,.91),E3(0,cap,cap*.4));D['brow']=D['head']@Matrix.Translation((0,0,brow));D['tail']=D['body']@about((0,.24,.32),E3(tail,0,tail*1.5))
  D['hem.1']=D['body'].lerp(I4,.5);D['hem.2']=about((0,-.17,.50),E3(hem,0,0));IR=Matrix.Translation((ir,0,lift))@about((-.17,-.02,.52),E3(-rol,0,0));D['iron']=IR
  D['steam']=IR@about((-.17,-.13,.56),None,(0,0,.05*st),max(.02,st))
  for s,n_,h in((-1,'R',hr or IR@AR[-1][2]),(1,'L',hl or AR[1][2])):S,E,H=AR[s];D['up.'+n_],D['lo.'+n_]=reach(S,E,H,D['body']@S,h,(s*1,.1,-.5))
  return D
 def iron(f):
  # to and fro over his own hem, a puff of steam at each end
  t=f-1;a=tau*t/72;x=.085+.095*sin(2*a);v=cos(2*a);st=max(0,sin(2*a-pi*.42))**2
  return pose_((3,2.5*sin(2*a),4*v),.012*sin(2*a+1),1+.012*sin(4*a),(10+2*sin(4*a),3*sin(2*a),-12*sin(2*a)),x,0,0,st,9*sin(2*a+.5),.003*sin(a),9*sin(2*a),3*sin(2*a+1))
 def whoosh(f):
  # a sheet leaves the basket: he throws both arms up, BOO, and nearly loses his cap
  t=f-1;k=ease([(0,0),(3,-.35),(7,1),(13,.9),(20,-.08),(24,0)],t);u=max(0,k)
  return pose_((-9*k,3*sin(t*.9)*u,0),.02*k,1+.16*k,(-14*u,5*sin(t)*u,0),.085,.0,0,.0+.9*u*(t<16),-26*u,.018*u,-24*u,-26*u,V((-.30-.02*sin(t),.0,.66+.34*u)) if t>4 and t<18 and u>.3 and 0 else None,V((.200+.13*u,-.050+.05*u,.540+.44*u)),.06*u)
 absclip(rig,'Ironing_Boo',25,whoosh);absclip(rig,'Ironing_Loop',73,iron);return root
# ---- the ghosts themselves: one sheet per car, one skeleton for all of them, three sheets to choose from
from mathutils.bvhtree import BVHTree
# eyes: x and z of the middle, half width and height. hem: height above the ground
GC={'buggy':dict(eye=(.46,1.04,.235,.300),hem=.60,tag=(.0,1.22,.85),puff=.55),'motorcycle':dict(eye=(.165,1.06,.135,.180),hem=.48,tag=(.0,.86,.46),puff=.30),'monster':dict(eye=(.88,1.78,.36,.45),hem=1.05,tag=(.0,1.80,1.15),puff=.7)}
def hem_(car):return GC[car]['hem']-.05
def ghost_car(car,tri=5200):
 C=GC[car];p_=WORK+'/drape_%s.blend'%car
 with bpy.data.libraries.load(p_) as (a,b_):b_.objects=a.objects
 src=b_.objects[0];bm=bmesh.new();bm.from_mesh(src.data);bpy.data.objects.remove(src);uvl=bm.loops.layers.uv.active
 # the longest points hang on the ground. Cut them off, then let the edge wave a little
 bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,C['hem']),plane_no=(0,0,1),clear_inner=True)
 seen=set();best=[]
 for v in bm.verts:
  if v in seen:continue
  st=[v];seen.add(v);g=[]
  while st:
   a=st.pop();g.append(a)
   for e in a.link_edges:
    o=e.other_vert(a)
    if o not in seen:seen.add(o);st.append(o)
  best=g if len(g)>len(best) else best
 k=set(best);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v not in k],context='VERTS')
 for v in bm.verts:
  if v.co.z<C['hem']+.02:a=atan2(v.co.x,-v.co.y);v.co.z+=.045*sin(a*11)+.03*sin(a*5+1)
 bmesh.ops.triangulate(bm,faces=bm.faces[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 if sum(f.normal.z*f.calc_area() for f in bm.faces)<0:bmesh.ops.reverse_faces(bm,faces=bm.faces[:])
 me=bpy.data.meshes.new('GhostSheet_'+car.capitalize());bm.to_mesh(me);bm.free();me.materials.clear();me.materials.append(MAT['sheet']);me.polygons.foreach_set('material_index',[0]*len(me.polygons));me.uv_layers[0].name='UVMap'
 nm=car.capitalize();root=empty('Ghost_'+nm);ob=bpy.data.objects.new('GhostSheet_'+nm,me);COL.objects.link(ob)
 if tris(ob)>tri:bpy.context.view_layer.objects.active=ob;m=ob.modifiers.new('d','DECIMATE');m.ratio=tri/tris(ob);m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
 me=ob.data;P=[v.co.copy() for v in me.vertices];lo=V([min(p[i] for p in P) for i in range(3)]);hi=V([max(p[i] for p in P) for i in range(3)]);c=(lo+hi)/2
 bones={'root':((c.x,c.y,0),(c.x,c.y,.4),None),'top':((c.x,c.y,hi.z*.6),(c.x,c.y,hi.z),'root'),'front':((0,lo.y*.8,hi.z*.5),(0,lo.y,.2),'root'),'back':((0,hi.y*.8,hi.z*.5),(0,hi.y,.2),'root'),'left':((hi.x*.8,c.y,hi.z*.5),(hi.x,c.y,.2),'root'),'right':((lo.x*.8,c.y,hi.z*.5),(lo.x,c.y,.2),'root')}
 rig=armature('Ghost_%s_Rig'%nm,bones,root);h0=C['hem']
 def wt(p):
  t=max(0,min(1,1-(p.z-h0)/(hi.z*.42)))**1.3;x=p.x/max(.01,hi.x);y=(p.y-c.y)/max(.01,(hi.y-lo.y)/2);q=x*x+y*y or 1;u=smoothstep(hi.z*.62,hi.z,p.z);w={'left' if x>0 else 'right':t*x*x/q,'back' if y>0 else 'front':t*y*y/q,'top':u*(1-t)};w['root']=max(0,1-sum(w.values()));return w
 def skin(o):
  o.parent=rig;gs={b.name:o.vertex_groups.new(name=b.name) for b in rig.data.bones}
  for v in o.data.vertices:
   for k,w in wt(v.co).items():
    if w>.002:gs[k].add([v.index],w,'REPLACE')
  m=o.modifiers.new('Rig','ARMATURE');m.object=rig
 skin(ob);me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
 # eye holes, cut by hand, with the headlights shining through
 T3=BVHTree.FromPolygons(P,[list(f.vertices) for f in me.polygons]);ex,ez,rx,rz=C['eye'];b=B()
 def on(x,z,o=.0):
  p,n,i,d=T3.ray_cast(V((x,lo.y-3,z)),V((0,1,0)));return V((x,(p.y if p else lo.y)-o,z))
 def oval(x,z,a,c_,sw,o,n=22,jag=0):
  v0,f0=len(b.v),len(b.f);G=[[b.vt(on(x,z,o))]]
  for t in(.25,.45,.65,.84,1):G.append([b.vt(on(x+a*t*(1+jag*(k%2)*(t==1))*cos(tau*k/n),z+c_*t*(1+jag*(k%2)*(t==1))*sin(tau*k/n),o)) for k in range(n)])
  for k in range(n):
   j=(k+1)%n;b.fc([G[0][0],G[1][k],G[1][j]],sw)
   for i in(1,2,3,4):b.fc([G[i][k],G[i+1][k],G[i+1][j],G[i][j]],sw)
  b.close(v0,f0,-Y)
 for s in(-1,1):
  k=1 if s<0 else 1.12;oval(s*ex,ez,rx*k,rz*k,'xblack',.055,26,.055);b.mat='glow';oval(s*ex*.97,ez-rz*.10,rx*.50,rz*.46,'glow',.076,16);oval(s*ex*.97-rx*.16,ez+rz*.10,rx*.14,rz*.13,'white',.092,8);b.mat='paint'
 e=b.make('GhostEyes_'+nm,None);skin(e)
 # from behind: the washing instructions, on two pegs
 b=B();tx,tz,ts=C['tag']
 def back(x,z,o=0):
  p,n,i,d=T3.ray_cast(V((x,hi.y+3,z)),V((0,-1,0)));return V((x,(p.y if p else hi.y)+o,z))
 v0,f0=len(b.v),len(b.f);n=5;G=[[b.vt(back(tx+ts*(i/n-.5),tz+ts*(j/n-.5),.085+.05*ts*(1-j/n))) for i in range(n+1)] for j in range(n+1)]
 for j in range(n):
  for i in range(n):b.fc([G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]],'wash',[(1-i/n,j/n),(1-(i+1)/n,j/n),(1-(i+1)/n,(j+1)/n),(1-i/n,(j+1)/n)])
 b.close(v0,f0,Y)
 for s in(-1,1):
  p=back(tx+s*ts*.38,tz+ts*.5,.13)
  for q in(-1,1):b.box((.030*ts*1.6,.05,.22*ts),'wood',.006,T(p+V((q*.026*ts,0,.03*ts)),(0,q*7,0)),1)
  b.ring((0,0,0),.032*ts,.009*ts,'chrome',8,4,M=frame(Y,Z,X,p+V((0,.01,.04*ts))))
 g_=b.make('GhostTag_'+nm,None);skin(g_);empty('Puff_Spot_'+nm,root,(C['puff'],hi.y+.05,hem_(car)))
 def pose_(z=0,sz=1,sx=1,rl=0,pt=0,f_=(0,0),bk=(0,0),l_=(0,0),r_=(0,0),tp=0):
  R0=Matrix.Translation((c.x,c.y,z))@E3(pt,rl,0).to_4x4()@Matrix.Diagonal((sx,sx,sz,1))@Matrix.Translation((-c.x,-c.y,0));D={'root':R0,'top':R0@Matrix.Translation((0,0,tp))}
  D['front']=R0@Matrix.Translation((0,-f_[0],f_[1]));D['back']=R0@Matrix.Translation((0,bk[0],bk[1]));D['left']=R0@Matrix.Translation((l_[0],0,l_[1]));D['right']=R0@Matrix.Translation((-r_[0],0,r_[1]));return D
 H=hi.z
 def drift(f):
  # floats along, the hem in the wind
  a=tau*(f-1)/48;w=lambda k,p:(.07*sin(k*a+p)+.03,.035*sin(k*a+p+1));return pose_(.06+.05*sin(2*a),1+.012*sin(2*a+1),1,2*sin(a),1.3*sin(2*a+.5),w(3,0),(.16+.10*sin(4*a),.10+.07*sin(4*a+1)),w(4,1),w(4,2.6),.02*sin(2*a))
 def boo(f):
  # rears up, sheet wide open. Frame 6 is when it hits
  k=ease([(0,0),(3,-.35),(5,1),(9,.85),(16,0)],f-1);u=max(0,k);return pose_(.06+.22*u-.05*max(0,-k),1+.16*k,1+.05*u,3*sin((f-1)*1.7)*u,-7*k,(.16*u+.03,.20*u),(.10,.04),(.30*u,.20*u),(.30*u,.20*u),.10*u)
 def appear(f):
  # comes down from above like a sheet that somebody shakes out, and lands on nothing
  t=f-1;q=ease([(0,2.2),(9,.0),(18,.06)],t);s_=ease([(0,.30),(6,.55),(10,.86),(13,1.08),(18,1)],t);w=1-smoothstep(4,14,t);return pose_(q*H*.55 if t<9 else q,s_,1+.12*w,5*w*sin(t),0,(.2*w,.5*w),(.2*w,.5*w),(.25*w,.45*w),(.25*w,.45*w),-.1*w)
 def vanish(f):
  # nobody home: the sheet falls flat on the road. Hide it on the last frame
  t=f-1;s_=ease([(0,1),(3,1.07),(12,.10),(15,.05),(20,.035)],t);w=smoothstep(4,13,t);return pose_(.05*(1-w)-h0*s_*.9*w,s_,1+.10*w,0,0,(.06*w,0),(.10*w,0),(.06*w,0),(.06*w,0),0)
 for n,k,fn in(('Ghost_Appear',19,appear),('Ghost_Boo',17,boo),('Ghost_Vanish',21,vanish),('Ghost_Drift',49,drift)):absclip(rig,n,k,fn,1)
 return root
def puffs():
 # what comes out of a ghost's exhaust. A baby ghost, 0.3 m, waves and dissolves
 root=empty('Ghost_Puff');b=B();n=14;b.lathe([(0,.36),(.06,.352),(.115,.32),(.142,.26),(.145,.18),(.150,.10),(.165,.02),(.150,.0),(0,.03)],'ghost',n)
 for i,v in enumerate(b.v):
  if v.z<.05:v.z+=.028*cos(atan2(v.y,v.x)*4)
 for s in(-1,1):
  b.ball((s*.050,-.128,.225),(.024,.014,.034),'xblack',9,5);b.tube([(s*.13,-.01,.17),(s*.20,-.03,.22),(s*.235,-.03,.28)],[.034,.028,.016],'ghost',7,sm=2,ends=True)
 b.ball((0,-.142,.155),(.018,.012,.022),'xblack',8,4);o=b.make('Puff_Mesh',root,sharp=80)
 def puff_(f):
  # leaves the pipe small, swells, wobbles up and is gone. Moves 1.6 m back and 1.2 m up in 24 frames
  t=(f-1)/24;k=ease([(0,.05),(6,1.05),(15,1.1),(24,.001)],f-1);o.location=(.12*sin(t*9),1.6*t**.7,1.2*t*t+.05);o.rotation_euler=(0,radians(14*sin(t*11)),radians(180+20*sin(t*7)));o.scale=(k,k,k*(1+.12*sin(t*14)))
 clip(o,'Puff_Rise',25,puff_,1);return root
def boo_():
 # BOO, in capital letters, and a ring of bed sheet that rolls outwards on the ground
 root=empty('Boo');b=B();q=[(1.02*cos(t)*(1.18 if i%2 else .92),.62*sin(t)*(1.24 if i%2 else .92)) for i,t in((i,tau*i/22) for i in range(22))];b.prism(q,.10,'navy',None,.02,T((0,.035,0))@frame(X,Z,-Y)@T(s=1.10));b.prism(q,.10,'ghost',None,.02,frame(X,Z,-Y));b.prism([(-.80,-.40),(.80,-.40),(.80,.40),(-.80,.40)],.01,'boo','ghost',.0,T((0,-.056,0))@frame(X,Z,-Y),art=('boo',-.84,-.46,.84,.46),back=False);b.prism([(-.16,-.50),(.14,-.56),(-.30,-.98)],.10,'ghost',None,.01,frame(X,Z,-Y));w=b.make('Boo_Word',root)
 b=B();n=48;R=((.86,.02,0),(.93,.36,1),(1.0,.44,1),(1.05,.30,1),(1.07,.03,0));G=[[b.vt((r*cos(tau*i/n)*4*(1+.02*sin(i*tau/n*12)*k),r*sin(tau*i/n)*4*(1+.02*sin(i*tau/n*12)*k),z*(1+.22*sin(i*tau/n*12)*k))) for i in range(n)] for r,z,k in R]
 for j in range(len(R)-1):
  for i in range(n):b.fc([G[j][i],G[j][(i+1)%n],G[j+1][(i+1)%n],G[j+1][i]],'ghost',[(.5,.2+.18*j)]*4)
 b.close(0,0)
 for k in range(6):
  a=tau*k/6;d=V((cos(a),sin(a),0));sd=V((-d.y,d.x,0))
  for s in(-1,1):b.ball(d*4.13+sd*s*.13+Z*.27,(.075,.075,.105),'xblack',9,5)
 g=b.make('Boo_Ring',root,sharp=70)
 def pop(f):
  t=f-1;k=ease([(0,.05),(3,1.25),(6,.95),(12,1.02),(16,.001)],t);w.scale=(1.6*k,)*3;w.rotation_euler=(0,radians(6*sin(t*1.6)*(t<9)),0);w.location=(0,0,.25*smoothstep(0,12,t));r=ease([(0,.05),(8,1),(16,1.06)],t);h=ease([(0,.3),(3,1.5),(9,1),(16,.02)],t);g.scale=(r,r,h);g.location=(0,0,0);g.rotation_euler=(0,0,radians(2*t))
 clip([w,g],'Boo_Pop',17,pop,1);return root
FILE='ghost-cars';LOOPS=('Ironing_Loop','Ghost_Drift');LIMIT={'Ironing_Mesh':6000,'GhostSheet_Buggy':5300,'GhostSheet_Motorcycle':5300,'GhostSheet_Monster':5300}
def icon_scene():
 # the car under its sheet says it all, with two dark wheels underneath
 show([bpy.data.objects['Ghost_Buggy']]);play('Ghost_Drift');bpy.context.scene.frame_set(1);b=B()
 for x,y,r,w in((.98,-1.0,.44,.34),(-.98,-1.0,.44,.34),(1.0,1.04,.50,.40),(-1.0,1.04,.50,.40)):
  M=T((x,y,r))@T(r=(0,90,0));b.lathe([(r*.62,-w/2),(r*.94,-w/2),(r,-w*.36),(r,w*.36),(r*.94,w/2),(r*.62,w/2)],'rubber',22,M);b.lathe([(0,-w*.44),(r*.60,-w*.44),(r*.60,w*.44),(0,w*.44)],['steel','orange','steel'],14,M)
 q=b.make('IconWheels',None);return [o for o in bpy.data.objects['Ghost_Buggy'].children_recursive if o.type=='MESH' and not o.hide_render]+[q],34,12
INSPECT={'Ghost_Buggy':(4,0,0),'Ghost_Motorcycle':(8,0,0),'Ghost_Monster':(13,0,0),'Ghost_Puff':(-1.5,0,0),'Boo':(-7,0,0)}
def level(n):
 O=bpy.data.objects
 for i in range(1,4):O['Fold_%d'%i].hide_render=i>{1:1,2:1,3:2,4:2,5:3}[n]
def build():
 collection('Ghost cars');return [ironing(),puffs(),boo_()]+[ghost_car(c) for c in GC if (not globals().get('ONLY') or c in ONLY)]
