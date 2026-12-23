# The lullaby singer on the crowd's own body: 21 bones, one picture, four distances. d is the distance, 0 near to 3 far. LOOK is coast, desert or dam
ART=os.path.dirname(ROOT);from regions import GLOW,MOONFACE
SRCRECT={'face':(0,0,1024,512),'torso':(0,512,512,256),'bottom':(512,512,512,256),'arm':(0,768,256,256),'skin':(256,768,256,256),'hair':(512,768,256,256),'eye':(768,768,256,256),'deck':(1024,0,512,1024),'hat':(1536,0,512,512)}
for i_,k_ in enumerate(['blush','brow','lash','white','root','gloss','trim','trim2','sole','strap','rail','fin','metal','band','flower','dark']):SRCRECT[k_]=(1536+128*(i_%4),512+128*(i_//4),128,128)
def n_(n,d,low=3):return max(low,round(n*(1,.60,.38,.24)[d]))
def materials(look):
 # colour, roughness/metal, and the moon shines. The glow is the same picture, only where GLOW says so
 def img(n,cs='sRGB'):i=bpy.data.images.load(SRC+'/maps/'+n+'.png',check_existing=True);i.colorspace_settings.name=cs;i.pack();return i
 m=bpy.data.materials.new('M_Lullaby');m.use_nodes=True;m.use_backface_culling=True;t=m.node_tree;b=t.nodes['Principled BSDF'];MAT['paint']=m;N='Lullaby_'+look.capitalize()
 a=t.nodes.new('ShaderNodeTexImage');a.image=img(N);a.location=(-700,300);t.links.new(a.outputs[0],b.inputs['Base Color'])
 o=t.nodes.new('ShaderNodeTexImage');o.image=img(N+'_ORM','Non-Color');o.location=(-700,-50);s=t.nodes.new('ShaderNodeSeparateColor');s.location=(-380,-50);t.links.new(o.outputs[0],s.inputs[0]);t.links.new(s.outputs[1],b.inputs['Roughness']);t.links.new(s.outputs[2],b.inputs['Metallic'])
 u=t.nodes.new('ShaderNodeTexCoord');q=t.nodes.new('ShaderNodeSeparateXYZ');t.links.new(u.outputs['UV'],q.inputs[0]);x,y,w,h=GLOW;last=None
 for k,(ax,op,v) in enumerate(((0,'GREATER_THAN',x/2048),(0,'LESS_THAN',(x+w)/2048),(1,'LESS_THAN',1-y/2048),(1,'GREATER_THAN',1-(y+h)/2048))):
  c=t.nodes.new('ShaderNodeMath');c.operation=op;c.inputs[1].default_value=v;t.links.new(q.outputs[ax],c.inputs[0])
  if last:g=t.nodes.new('ShaderNodeMath');g.operation='MULTIPLY';t.links.new(last.outputs[0],g.inputs[0]);t.links.new(c.outputs[0],g.inputs[1]);last=g
  else:last=c
 g=t.nodes.new('ShaderNodeMath');g.name=g.label='Moonlight';g.operation='MULTIPLY';g.inputs[1].default_value=.38;t.links.new(last.outputs[0],g.inputs[0]);t.links.new(a.outputs[0],b.inputs['Emission Color']);t.links.new(g.outputs[0],b.inputs['Emission Strength'])
def start(look):
 # the crowd's file with its skeleton and clips. Never saved back
 global ARM,COL,LOOK
 LOOK=look;bpy.ops.wm.open_mainfile(filepath=ART+'/surfers/crowd/surfer-crowd.blend',load_ui=False);ARM=next(o for o in bpy.data.objects if o.type=='ARMATURE');materials(look);COL=bpy.context.scene.collection;s=bpy.context.scene;s.render.fps=30
 for p in ARM.pose.bones:p.rotation_mode='QUATERNION'
 # rod and moon hang on the collarbones, so the arms must not be glued to them. Rest pose and names stay the same
 bpy.context.view_layer.objects.active=ARM;ARM.hide_set(False);ARM.hide_viewport=False;bpy.ops.object.mode_set(mode='EDIT')
 for n in('upperarm.R','upperarm.L'):ARM.data.edit_bones[n].use_connect=False
 bpy.ops.object.mode_set(mode='OBJECT')
 return s
def pieces(bm):
 seen=set()
 for v in bm.verts:
  if v in seen:continue
  st=[v];seen.add(v);g=[]
  while st:
   a=st.pop();g.append(a)
   for e in a.link_edges:
    b=e.other_vert(a)
    if b not in seen:seen.add(b);st.append(b)
  yield g
def arm_uv(p,s):
 # sleeves use the left quarter of the jacket's picture: along the arm, and round it to the seam and back, so there is no jump
 b=ARM.data.bones;S,E,H=b['upperarm.'+s].head_local,b['upperarm.'+s].tail_local,b['forearm.'+s].tail_local
 def on(A,B_):d=(B_-A);t=(p-A).dot(d)/d.length_squared;return t,(p-A-d*max(0,min(1,t)))
 t1,r1=on(S,E);t2,r2=on(E,H);far=r2.length<r1.length;t,r,d=(t2,r2,(H-E)) if far else (t1,r1,(E-S));d=d.normalized();x=(Y-d*Y.dot(d)).normalized();a=atan2(r.dot(d.cross(x)),r.dot(x))
 return (.015+.215*abs(a)/pi,1-(.03+.94*max(0,min(1,((t+1) if far else max(0,t))/2))))
def wrist(p):
 # how far along the lower arm a point is: past .90 it sticks out of the cuff and is skin, not sleeve
 b=ARM.data.bones['forearm.'+('R' if p.x<0 else 'L')];d=b.tail_local-b.head_local;return (p-b.head_local).dot(d)/d.length_squared
def body(d):
 # Bo from the crowd without clothes, shoes, hair and eyes, his arms puffed up into sleeves, his picture moved into ours
 src=bpy.data.objects['surfer-bo_LOD%d'%d];me=src.data.copy();ob=bpy.data.objects.new('body',me);COL.objects.link(ob);ob.parent=ARM
 for g in src.vertex_groups:ob.vertex_groups.new(name=g.name)
 gi={g.name:g.index for g in ob.vertex_groups};gn={i:n for n,i in gi.items()};bm=bmesh.new();bm.from_mesh(me);uv=bm.loops.layers.uv.active;dl=bm.verts.layers.deform.active;out=set();bm.normal_update()
 px=lambda l:(l[uv].uv.x*4096-2048,(1-l[uv].uv.y)*4096-3072)
 def key(f):
  L=[px(l) for l in f.loops];cx,cy=sum(a for a,_ in L)/len(L),sum(b for _,b in L)/len(L);return next((k for k,(x,y,w,h) in SRCRECT.items() if x<=cx<x+w and y<=cy<y+h),'')
 def put(l,reg,u,v):x,y,w,h=REG[reg];l[uv].uv=((x+4+u*(w-8))/2048,1-(y+h-4-v*(h-8))/2048)
 sleeve=set()
 for g in pieces(bm):
  top={gn[max(v[dl].items(),key=lambda a:a[1])[0]] for v in g};z0,z1=min(v.co.z for v in g),max(v.co.z for v in g);F={f for v in g for f in v.link_faces};K={key(f) for f in F};x0,x1=min(v.co.x for v in g),max(v.co.x for v in g)
  if 'board' in top or K&{'hat','hair','root','white','eye','lash','brow','strap','deck'} or (d<2 and K<={'sole','trim','trim2'}):out|=set(g);continue
  if top&{'upperarm.R','upperarm.L'} or (top<={'forearm.R','forearm.L','upperarm.R','upperarm.L','clavicle.R','clavicle.L'}):sleeve|=set(g)
  if 'hand.R' in top and ((d<2 and len(g)<60 and x0<-.60) or (d==2 and len(g)<10)):out|=set(g);continue      # the little finger he waves with
  if 'hand.R' in top and d<2 and x0>-.480 and x1<-.40 and len(g)<60:out|=set(g);continue                     # his index finger gets longer, see below
 nm={v:v.normal.copy() for v in sleeve}
 for f in bm.faces:
  if f.verts[0] in out:continue
  if f.verts[0] in sleeve:
   c=f.calc_center_median();s='R' if c.x<0 else 'L'
   if wrist(c)>.90:
    for l in f.loops:put(l,'skin',.5,.5)
    continue
   for l in f.loops:put(l,'seq',*arm_uv(l.vert.co,s))
   continue
  k=key(f);k=dict(sole='skin',flower='cord',trim2='trimA',trim='trimB',metal='gold').get(k,k);sx,sy,sw,sh=SRCRECT[key(f)];x,y,w,h=REG[k if k in REG else 'skin']
  if k=='trimB' and d>1:k='skin';x,y,w,h=REG[k]
  for l in f.loops:a,b=px(l);l[uv].uv=((x+(a-sx)*w/sw)/2048,1-(y+(b-sy)*h/sh)/2048)
 for v,n in nm.items():
  w=v[dl]
  if wrist(v.co)>.90:continue
  v.co+=n*(.020+(.012 if w.get(gi['forearm.R'],0)+w.get(gi['forearm.L'],0)>.5 else .004))
 for v in bm.verts:
  w=v[dl]
  for s in 'RL':      # nothing on him hangs on the collarbones: those two carry the rod and the moon
   c=gi.get('clavicle.'+s,-1)
   if c in w:w[gi['chest']]=w.get(gi['chest'],0)+w[c];del w[c]
   if d<2 and w.get(gi.get('foot.'+s,-1),0)>.5 and v.co.z<.13:v.co.z-=.030*(1-v.co.z/.13)*1.25   # barefoot, so his soles come down to the ground
 bmesh.ops.delete(bm,geom=list(out),context='VERTS');bm.to_mesh(me);bm.free();me.materials.clear();me.materials.append(MAT['paint']);me.polygons.foreach_set('material_index',[0]*len(me.polygons));me.uv_layers[0].name='UVMap';m=ob.modifiers.new('Rig','ARMATURE');m.object=ARM;return ob
def one(name,obs):
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.hide_set(False);o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=obs[0];o.name=o.data.name=name
 while len(o.modifiers)>1:o.modifiers.remove(o.modifiers[-1])
 return o
def sheet(b,G,reg,uv,ws=None,out=None,back=None):
 # a grid of points. G[row][column], uv(i,j) in 0..1, ws(i,j) bones. back: the same again from behind, in this colour, this far inside
 v0,f0=len(b.v),len(b.f);I=[[b.vt(p,ws(i,j) if ws else None) for j,p in enumerate(r)] for i,r in enumerate(G)]
 for i in range(len(G)-1):
  for j in range(len(G[0])-1):b.fc([I[i][j],I[i][j+1],I[i+1][j+1],I[i+1][j]],reg,[uv(i,j),uv(i,j+1),uv(i+1,j+1),uv(i+1,j)])
 b.close(v0,f0,out)
# ---------------------------------------------------------------- jacket, or dressing gown
# height, half width, half depth, middle, half of the opening in degrees, bones
COAT=[(.625,.300,.250,.000,52,'hem'),(.74,.262,.218,-.005,44,'pelvis'),(.86,.236,.196,-.010,36,'waist'),(.98,.232,.194,-.022,31,'ribs'),(1.10,.238,.196,-.038,30,'chest'),(1.19,.222,.178,-.048,33,'chest'),(1.255,.150,.128,-.055,48,'chest'),(1.285,.112,.105,-.055,58,'chest')]
GOWN=[(.330,.372,.330,.010,48,'leg'),(.48,.345,.300,.005,42,'leg')]+[(.625,.312,.268,.000,37,'hem'),(.74,.268,.226,-.005,30,'pelvis')]+COAT[2:]
def coat_rows(d):
 R_=GOWN if LOOK=='dam' else COAT
 return R_ if d<2 else [R_[i] for i in ((0,2,4,6,9) if LOOK=='dam' else (0,2,4,7))] if d==2 else [R_[i] for i in ((0,3,7,9) if LOOK=='dam' else (0,2,5,7))]
def bones_of(k,x):
 s='L' if x>0 else 'R';t=min(1,abs(x)/.12)
 return {'pelvis':{'pelvis':1},'waist':{'pelvis':.35,'spine':.65},'ribs':{'spine':.5,'chest':.5},'chest':{'chest':1},'hem':{'pelvis':1-.22*t,'thigh.'+s:.22*t},'leg':{'pelvis':1-.55*t,'thigh.'+s:.55*t}}[k]
def coat_at(r,a,o=0):
 # a point on the jacket. a: degrees from the front, positive to his left
 z,rx,ry,cy,gap,k=r;t=radians(a);return V(((rx+o)*sin(t),cy-(ry+o)*cos(t),z))
def coat(b,d):
 R_=coat_rows(d);n=(24,11,7,6)[d];T_=[(r[0]-R_[0][0])/(R_[-1][0]-R_[0][0]) for r in R_];uz=lambda z:max(0,min(1,(z-.60)/(1.285-.60))) if LOOK!='dam' else max(0,min(1,(z-.33)/(1.285-.33)))
 an=lambda r,j:r[4]+(360-2*r[4])*j/n
 for o,reg in((0,'seq'),(-.016,'lining')):
  if o and d==3:continue
  G=[[coat_at(r,an(r,j),o) for j in range(n+1)] for r in R_];W_=lambda i,j:bones_of(R_[i][5],G[i][j].x)
  v0,f0=len(b.v),len(b.f);I=[[b.vt(p,W_(i,j)) for j,p in enumerate(q)] for i,q in enumerate(G)];U=lambda i,j:(.262+.732*an(R_[i],j)/360,uz(R_[i][0])) if reg=='seq' else (j/n,T_[i])
  for i in range(len(G)-1):
   for j in range(n):q=[(i,j),(i,j+1),(i+1,j+1),(i+1,j)];q=q if not o else q[::-1];b.fc([I[a][c] for a,c in q],reg,[U(a,c) for a,c in q])
 if d<3:
  # satin lapels down both edges, and fur or satin round the hem and the neck
  fl=LOOK=='dam'
  for s in(-1,1):
   P=[coat_at(r,s*(r[4]+(2 if fl else 5)),.010) for r in R_];ws=[bones_of(r[5],p.x) for r,p in zip(R_,P)];w=[(.034,.030) if fl else (.012+.050*sin(pi*min(1,max(0,.12+.95*t)))**.8,.011) for t in T_];N_=[V((p.x,p.y+.05,0)).normalized() for p in P]
   rows=[]
   for i,p in enumerate(P):t_=V((N_[i].y,-N_[i].x,0));rows.append((p,t_*w[i][0],N_[i]*w[i][1]))
   b.loft(rows,'fluff' if fl else 'satin',(7 if fl else 8,5,3)[d],True,ws=ws)
  r=R_[0];m=n if d<2 else 6;P=[coat_at(r,an(r,j),0) for j in range(n+1)];b.tube(P,.030 if fl else .012,'fluff' if fl else 'satin',(5 if fl else 6,3,3)[d],up=Z,ws=[bones_of(r[5],p.x) for p in P])
  r=R_[-1];P=[coat_at((r[0]-.005,r[1]+.004,r[2]+.004,*r[3:]),an(r,j)) for j in range(n+1)];b.tube(P,(.034 if fl else .026,.030 if fl else .016),'fluff' if fl else 'satin',(5 if fl else 6,3,3)[d],up=Z,ws=[{'chest':1}]*len(P))
 if d<2:
  # shoulder pads
  for s,n2 in((-1,'R'),(1,'L')):
   v0=len(b.v);b.ball((s*.215,-.050,1.185),(.100,.105,.080),'seq',(12,6)[d],(7,4)[d],rot=(0,s*24,0),uv=lambda u,v:(.02+.2*u,.70+.28*v))
   for i in range(v0,len(b.v)):b.w[i]={'chest':.45,'upperarm.'+n2:.55}
def cuffs(b,d):
 for s in 'RL':
  E,H=ARM.data.bones['forearm.'+s].head_local,ARM.data.bones['forearm.'+s].tail_local;v=(H-E).normalized();b.bone='forearm.'+s;M=aim(E.lerp(H,.80),v,Y)
  if LOOK=='dam' and d<2:b.ring((0,0,.022),.074,.042,'fluff',(12,6,5,5)[d],(6,4,3,3)[d],M=M)
  elif d<3:
   b.lathe([(.060,-.058),(.104,-.050),(.108,.026),(.088,.034)],'satin',(14,8,4)[d],M,cap=False)
   if d<1:b.lathe([(.066,.020),(.090,.026),(.088,.058),(.056,.062)],'white',n_(14,d,5),M,cap=False)
   if d==0:b.ball(M@V((.110,0,-.010)),.017,'gold',8,5)
def strip(b,p,q,t,n,k,ws=None):
 # one leather strip, seen from both sides
 for s in(1,-1):
  v0,f0=len(b.v),len(b.f);o=V(n).normalized()*.003*s;i=[b.vt(x+o,w) for x,w in((p-t,ws and ws[0]),(p+t,ws and ws[0]),(q+t*k,ws and ws[1]),(q-t*k,ws and ws[1]))];b.fc(i if s>0 else i[::-1],'fluff');b.close(v0,f0,V(n)*s)
def fringe(b,d):
 # a cowboy's fringe: under the arms, and once across chest and back
 if d>2:return
 for s in(-1,1) if d<2 else ():
  n2='RL'[s>0];S,E,H=[V(p) for p in(ARM.data.bones['upperarm.'+n2].head_local,ARM.data.bones['upperarm.'+n2].tail_local,ARM.data.bones['forearm.'+n2].tail_local)];P=[S.lerp(E,t) for t in(.25,.55,.85)]+[E.lerp(H,t) for t in(.12,.40,.70)];N=(4,2,1)[d];q=[]
  for (a,bn),(c,_) in zip([(p,'upperarm.'+n2) for p in P[:3]]+[(p,'forearm.'+n2) for p in P[3:]],[(p,0) for p in P[1:]]+[(P[-1]*2-P[-2],0)]):q+=[(a.lerp(c,k/N),bn) for k in range(N)]
  for i,(p,bn) in enumerate(q):
   b.bone=bn;up=i<3*N;dn=V((s*.35,.35,-1)).normalized() if up else V((s*.15,.55,-.85)).normalized();p=p+dn*.078;L=.125+.022*(i%2);along=((E-S) if up else (H-E)).normalized()*(.022,.042,.08)[d];strip(b,p,p+dn*L,along,dn.cross(along),.55)
 n=(36,16,6)[d]
 for j in range(n):
  a=40+280*(j+.5)/n;z=1.105;p=coat_at((z,.240,.198,-.038,0,0),a,.010);q=coat_at((z-.115-.02*(j%2),.244,.202,-.030,0,0),a,.014);t=V((cos(radians(a)),sin(radians(a)),0))*(.019,.040,.075)[d];strip(b,p,q,t,V((p.x,p.y+.04,0)),.6,({'chest':1},{'chest':.6,'spine':.4}))
# ---------------------------------------------------------------- his face
def face(b,d):
 b.bone='head'
 for s in(-1,1):
  c=V((s*.105,-.262,1.535))
  if d<2:
   b.ball(c,(.086,.092,.098),'lid',(15,9)[d],(9,6)[d],rot=(0,0,s*14))
   # closed, and very moved by himself
   R3=E3(0,0,s*14);arc_=lambda a,o=0:c+R3@V((.0885*sin(radians(a))*(1+o),-(.0945+o*.09)*cos(radians(a))*.985,-.020-.030*cos(radians(a*1.25))-.02*o*5*0));P=[arc_(a) for a in(-68,-45,-22,0,22,45,68)];b.tube(P,[.006,.010,.012,.0125,.012,.010,.006],'brow',n_(6,d,4),up=Z,sm=2 if d==0 else 0)
   for a in((-50,-18,18,50) if d==0 else (-50,50)):p=arc_(a);o=R3@V((sin(radians(a)),-cos(radians(a)),-.55));b.tube([p,p+o*.026,p+o*.046+Z*.010],[.008,.006,.0015],'brow',4)
   # eyebrows up in the middle
   P=[(s*.030,-.352,1.708),(s*.075,-.366,1.712),(s*.135,-.345,1.682),(s*.195,-.285,1.640)];b.tube(P,[(.016,.015),(.025,.020),(.023,.019),(.008,.008)],'brow',n_(9,d,5),up=Z,sm=2 if d==0 else 0,ends=d==0)
   # tears
   for (x,y,z,r) in(((.150,-.322,1.425,.030),(.168,-.285,1.335,.025)) if s<0 else ((.128,-.336,1.400,.031),(.176,-.300,1.445,.020)))[:2 if d==0 else 1]:b.lathe([(0,-.92*r),(.72*r,-.70*r),(r,-.10*r),(.70*r,.70*r),(.22*r,1.55*r),(0,2.0*r)],'tear',n_(12,d,6),T((s*x,y,z),(12,0,s*6),(1,.72,1)))
  else:
   b.box((.155,.06,.026),'brow',0,T((s*.108,-.345,1.500),(0,0,s*12)),1)
   b.box((.17,.05,.040),'brow',0,T((s*.112,-.345,1.680),(0,s*22,s*12)),1) if d==2 else 0
   b.box((.060,.05,.10),'tear',0,T((s*.150,-.325,1.395)),1) if d==2 else 0
def wave(b,d):
 # hair in one perfect wave, with foam on it. Side view: y, z, half width, half thickness
 b.bone='head'
 if d<3:b.ball((0,-.068,1.600),(.292,.246,.225),'hair',(18,9,6,6)[d],(7,4,3,3)[d],z0=.52,uv=lambda u,v:(u,v))
 if d<2:
  for s in(-1,1):b.loft([((s*.262,-.120,1.70),Y*.055,X*.028),((s*.284,-.135,1.60),Y*.046,X*.024),((s*.284,-.150,1.50),Y*.026,X*.014)],'hair',(7,4)[d])
 if LOOK=='dam':return curlers(b,d)
 P=[(.150,1.470,.205,.040),(.205,1.620,.268,.090),(.185,1.800,.292,.128),(.090,1.960,.300,.150),(-.070,2.070,.300,.150),(-.250,2.105,.292,.128),(-.395,2.050,.276,.098),(-.462,1.945,.250,.070),(-.440,1.850,.215,.050),(-.368,1.812,.170,.034),(-.310,1.846,.120,.016)]
 if d==2:P=[P[i] for i in(0,2,4,6,9)]
 if d==3:P=[(.170,1.62,.24,.08),(.090,1.93,.30,.15),(-.250,2.08,.29,.13),(-.450,1.90,.21,.06)]
 k=(2,1,1,1)[d];q=catmull([V((*p[:2],0)) for p in P],k);w=catmull([V((p[2],p[3],0)) for p in P],k);rows=[]
 for i,p in enumerate(q):t=(q[min(i+1,len(q)-1)]-q[max(i-1,0)]).normalized();o=V((0,-t.y,t.x));rows.append(((0,p.x,p.y),X*w[i].x,V((0,o.y,o.z))*w[i].y))
 N=len(rows)
 # grooves run along the wave like combed hair
 b.loft(rows,'hair',(24,12,7,5)[d],True,k=.82,uv=lambda u,v:(u,v),ring=(lambda i,a,c:(a*(1+.030*cos(atan2(a,c)*13)),c*(1+.09*cos(atan2(a,c)*13)))) if d==0 else None)
 if d<3:
  # foam along the crest where it breaks
  F=[(x*1.03,y-.024,z-.004,q) for x,y,z,q in ((-.292,-.330,2.010,.030),(-.262,-.398,1.972,.046),(-.205,-.446,1.945,.057),(-.130,-.474,1.925,.064),(-.045,-.486,1.915,.068),(.045,-.486,1.916,.069),(.130,-.472,1.928,.063),(.205,-.444,1.948,.056),(.262,-.396,1.975,.045),(.292,-.328,2.012,.030))]
  b.tube([p[:3] for p in F[::(1,1,3)[d]]],[p[3]*(.85,.95,1.1)[d] for p in F[::(1,1,3)[d]]],'foam',(8,5,4)[d],up=Z,ends=d<2)
  if d==0 and LOOK=='coast':[b.ball((x+u,y-.012,z+.030*(-1)**i),r*.80,'foam',6,4) for i,((x,y,z,r),u) in enumerate(zip(F[1:-1],(0,.01,-.01,.012,0,-.012,.008,0)))];[b.ball(p,r,'foam',7,5) for p,r in(((-.115,-.462,2.010),.026),((.085,-.468,2.015),.022),((.02,-.535,1.985),.018))]
 if LOOK=='desert':
  # a very small cowboy hat rides the wave
  b.on(T((.02,-.085,2.215),(-14,9,0)));m=(14,6,3,4)[d];b.loft([((0,0,.0),X*.05,Y*.05),((0,0,-.012),X*.235,Y*.17),((0,0,.012),X*.240,Y*.175),((0,0,.016),X*.125,Y*.115)],'white',m,True,ring=(lambda i,a,c:(a,c)));b.loft([((0,0,.005),X*.128,Y*.112),((0,0,.10),X*.118,Y*.098),((0,0,.158),X*.098,Y*.070),((0,0,.150),X*.045,Y*.020)],'white',m,True)
  if d==0:b.lathe([(.131,.014),(.129,.048)],'rod',m,T(s=(1,.88,1)),cap=False)
  b.M=b.stack.pop()
def curlers(b,d):
 # still working on the wave
 C=[((0,-.235,1.870),0,.24,.085,'curlA'),((0,-.070,1.930),0,.25,.092,'curlB'),((0,.105,1.875),0,.24,.085,'curlA')]
 if d<2:C+=[((s*.262,-.115,1.790),s*62,.17,.070,'curlB') for s in(-1,1)]+[((s*.258,.060,1.745),s*66,.17,.070,'curlA') for s in(-1,1)]
 if d==2:C+=[((s*.275,-.03,1.775),s*64,.20,.080,'curlB') for s in(-1,1)]
 if d==0:C+=[((0,.205,1.735),0,.22,.075,'curlB')]
 for c,r,L,R_,sw in C:
  M=T(c,(0,r,0))@frame(Y,Z,X);m=(11,5,3,4)[d];b.on(M)
  if d<3:b.lathe([(R_*.95,-L*.86),(R_*1.10,-L*.3),(R_*1.10,L*.3),(R_*.95,L*.86)] if d==0 else [(R_*1.05,-L*.86),(R_*1.05,L*.86)] if d==1 else [(R_*1.1,-L),(R_*1.1,-L*.7),(R_*1.1,L*.7),(R_*1.1,L)],'hair' if d<2 else [sw,'hair',sw],m,cap=d==2)
  else:b.lathe([(R_*1.08,-L*.95),(R_*1.08,L*.95)],sw,m)
  for s in(-1,1):
   if d<2:b.lathe([(R_*1.15,s*L*.78),(R_*1.15,s*L),(R_*.62,s*L)] if d<2 else [(R_*1.15,s*L*.72),(R_*1.15,s*L)],sw,m,cap=d==2)
   if d<2:b.disc((0,0,s*L*.93),(0,0,s),R_*.66,'hairdk',m)
  if d==0:b.tube([(R_*1.14*cos(a),R_*1.14*sin(a),0) for a in(tau*i/12 for i in range(7))],.011,'white',4,up=Z)
  b.M=b.stack.pop()
# ---------------------------------------------------------------- hands, bow tie, ukulele
def finger(b,d):
 # the finger he puts on his lips
 b.bone='hand.R';P=[(-.437,-.392,1.255),(-.436,-.402,1.345),(-.438,-.424,1.425),(-.440,-.440,1.480)];r=[.036,.034,.032,.028]
 if d<2:b.tube(P,r,'skin',n_(10,d,6),up=X,ends=True);b.ball((-.557,-.432,1.222),(.034,.066,.040),'skin',n_(10,d,6),n_(7,d,4),rot=(0,14,0))
 else:b.tube([P[0],P[3]],.036,'skin',4)
def tie(b,d):
 if d==2 and LOOK!='coast':return
 b.bone='chest'
 if LOOK=='coast' or d>1:
  c=V((0,-.232,1.215));
  for s in(-1,1):b.loft([(c+X*s*.014,Y*.018,Z*.024),(c+X*s*.070+Y*-.012,Y*.034,Z*.062),(c+X*s*.128+Y*.008,Y*.030,Z*.078),(c+X*s*.146+Y*.016,Y*.010,Z*.070)],'bow',(12,6,3)[d],k=.8)
  b.ball(c+Y*-.012,(.028,.030,.034),'bow',n_(10,d,5),n_(7,d,3))
 elif LOOK=='desert':
  # a bolo tie with a golden moon
  for s in(-1,1):b.tube([(s*.115,-.150,1.262),(s*.070,-.215,1.205),(s*.012,-.240,1.120),(s*.030,-.240,1.00),(s*.034,-.232,.93)],.010,'hairdk',(5,3)[d],up=Y);b.lathe([(.011,0),(.015,-.010),(.012,-.045),(0,-.055)],'gold',7,T((s*.034,-.232,.93)))
  b.prism([(.050*cos(a),.050*sin(a)) for a in(radians(40+280*i/16) for i in range(17))][::d+1]+[(.014+.034*cos(a),.034*sin(a)) for a in(radians(300-240*i/12) for i in range(13))][::d+1],.024,'star',None,.005 if d==0 else 0,frame(X,Z,-Y,(0,-.258,1.125))@T(r=(0,0,18)))
 else:
  # a flannel round his neck
  for s in(-1,1):b.loft([((s*.120,-.140,1.275),X*.030,Y*.030),((s*.105,-.225,1.180),X*.052,Y*.018),((s*.092,-.238,1.02),X*.056,Y*.015),((s*.090,-.232,.93),X*.056,Y*.013)],['bow','bow','white'],(8,4)[d],k=.7,ws=['chest','chest',{'chest':.6,'spine':.4},{'chest':.4,'spine':.6}])
 if LOOK=='dam' and d<2:
  # the belt of his dressing gown
  b.bone='pelvis';r=(.80,.262,.218,-.008,30,'waist');q=[coat_at(r,a,.004) for a in range(-180,181,(20,40)[d])][:-1];b.tube(q,[(.012,.030)]*len(q),'curlB',(5,3)[d],up=Z,closed=True,ws=[{'pelvis':.6,'spine':.4}]*len(q))
  for s in(-1,1):b.tube([(0,-.236,.80),(s*.060,-.262,.835),(s*.085,-.262,.795),(0,-.240,.795)],.013,'curlB',(5,3)[d],sm=2 if d==0 else 0);b.tube([(0,-.240,.795),(s*.035,-.270,.70),(s*.050,-.285,.60)],[.013,.013,.020],'curlB',(5,3)[d],ends=d==0)
GRIP=V((.415,-.300,1.00));LEAN=V((.10,-.03,1)).normalized()
def uke(b,d):
 # much too small for him. In the rest pose he holds it by the neck like a bottle. Up is the head, the strings face the front
 b.bone='board';b.on(aim(GRIP,LEAN,Y))
 out=[];TB=[(-1,.0),(-.93,.058),(-.72,.104),(-.42,.120),(-.10,.104),(.16,.082),(.42,.084),(.70,.086),(.92,.056),(1,.0)];n=(28,16,10,6)[d]
 for i in range(n):a=tau*(i+.5)/n;t=cos(a);w=interp(TB,t);out.append((copysign(w,sin(a)),-.315-.150*-t))
 # outline in x (across) and z (along the neck). The front looks to -Y
 M=frame(X,Z,-Y);b.prism(out,.070,'wood','wooddk',.010 if d==0 else 0,M)
 if d<3:
  v0,f0=len(b.v),len(b.f);m=[b.vt((x*.93,-.0365,(z+.315)*.95-.315)) for x,z in out];c=b.vt((0,-.0365,-.315));U=lambda x,z:(.5+(z+.315)/.150*.42+.02,.5-x/.135*.48)
  for i in range(len(out)):j=(i+1)%len(out);b.fc([c,m[i],m[j]],'uke',[U(0,-.315),U(*out[i]),U(*out[j])])
  b.close(v0,f0,b.M.to_3x3()@-Y)
 b.box((.040,.040,.30),'wooddk',.006 if d==0 else 0,T((0,-.018,-.045)),1);b.box((.070,.030,.095),'wood',.008 if d==0 else 0,T((0,-.008,.145),(-10,0,0)),1)
 if d==0:
  for s in(-1,1):
   for z in(.120,.165):b.ball((s*.045,-.006,z),(.014,.010,.012),'gold',7,5)
  for x in(-.012,-.004,.004,.012):b.tube([(x,-.041,-.38),(x,-.041,.10)],.0014,'white',3)
  for z in(-.08,0,.08):b.box((.041,.004,.004),'gold',0,T((0,-.039,z)),1)
 b.M=b.stack.pop()
# ---------------------------------------------------------------- the moon on its rod
TIP=V((0,-.140,4.120));MC=V((.175,-.140,3.080))      # end of the rod, and the middle of the moon's arc
def rod(b,d):
 # his own fishing rod, stuck down the back of the jacket. Hangs on the left collarbone, which never moves by itself in any clip
 b.bone='clavicle.L';P=[(.085,.025,1.100),(.095,.165,1.300),(.075,.345,1.700),(.030,.505,2.500),(0,.500,3.400),(0,.290,3.930),(0,.020,4.110),TIP];r=[.030,.030,.027,.024,.021,.017,.014,.012];r=[a*(1,1,1.35,1.8)[d] for a in r]
 if d==3:P,r=[P[1],P[3],P[5],P[7]],[r[1],r[3],r[4],r[5]]
 k=(2,1,1,1)[d];b.tube(P,r,'rod',(6,4,3,3)[d],up=X,sm=k,ends=d<2)
 if d<2:
  q=catmull([V(p) for p in P],6);b.tube([q[3],q[7],q[10]],[.044,.041,.038],'cork',(8,5)[d],ends=d==0);M=T(q[12]+V((0,.065,-.01)),(0,90,0));C_=q[12]+V((0,.065,-.01));b.lathe([(.040,-.045),(.078,-.040),(.078,-.026),(.050,-.020),(.050,.020),(.078,.026),(.078,.040),(.040,.045)],['gold','gold','gold','white','gold','gold','gold'],(12,6)[d],M)
  if d==0:b.tube([C_+V(p) for p in((.044,.01,0),(.074,.03,0),(.074,.055,.062),(.114,.055,.062))],.011,'steel',6,ends=True)
  for i in((17,24,30,35,38) if d==0 else ()):b.ring((0,0,0),.028-.0004*i,.007,'gold',8,4,M=aim(q[i],(q[i+1]-q[i-1]).normalized()))
def moon_uv(p):
 return max(.01,min(.99,.5+(p.x-MOONX)/1.70)),max(.01,min(.99,.5+(p.z-3.150)/1.70))
MOONX=.02
def crescent(d):
 # thickest on his right. t runs from horn to horn
 n=(24,11,8,6)[d];R_=.545;o=[]
 for i in range(n+1):
  t=-1+2*i/n;a=radians(180+126*t);w=.268*max(0,1-abs(t)**2.3)**.75+.004;c=MC+V((cos(a)*R_*1.02,0,sin(a)*R_*.98*-1));o.append((c+V((0,0,.070)),V((cos(a),0,-sin(a))),w,.175*max(0,1-abs(t)**2.6)**.62+.004))
 return o
def moon(b,d):
 # the moon hangs on the right collarbone, so it can swing on the line, and in the end fall off
 b.bone='clavicle.R';v0,f0=len(b.v),len(b.f);rows=[(c,u*w,Y*q) for c,u,w,q in crescent(d)];b.loft(rows,'moon',(16,8,6,5)[d],True,k=.88);M=[]
 for f in range(f0,len(b.f)):b.uv[f]=['moon',[moon_uv(b.v[i]) for i in b.f[f]]]
 # his nose, on both sides, since he looks both ways
 if d<2:
  for s in(-1,1):
   v0,f0=len(b.v),len(b.f);b.ball((MF.x,MC.y+s*.185,MF.z-.005),(.038,.045,.040),'moon',n_(12,d,6),n_(8,d,4))
   for f in range(f0,len(b.f)):b.uv[f]=['moon',[(.62,.36)]*len(b.f[f])]
 top=max((c+u*w for c,u,w,_ in crescent(d)),key=lambda p:p.z);b.tube([TIP,V((TIP.x*.5+top.x*.5,TIP.y,(TIP.z+top.z)/2)),top-Z*.03],(.007,.009,.014,.02)[d],'line',n_(5,d,3))
 if d<2:b.ring((0,0,0),.030,.009,'gold',(10,6)[d],4,M=T(top+Z*.018)@frame(X,Z,Y))
 # two stars, one from each horn
 for p,L,r,a in(((.505,-.140,3.625),.36,.150,8),((.395,-.140,2.700),.30,.125,-14)):
  p=V(p);q=p-Z*L;b.tube([p,q+Z*r*.7],(.006,.008,.012,.02)[d],'line',n_(5,d,3))
  c=q-Z*r*.2;P=star(r,.52,5,radians(a));k=len(P)
  for s in(-1,1):
   v1,f1=len(b.v),len(b.f);m=b.vt(c+Y*s*r*.42);e=[b.vt(c+V((x,0,z))) for x,z in P]
   for i in range(k):b.fc([m,e[i],e[(i+1)%k]],'star')
   b.close(v1,f1,Y*s)
MF=V((MOONX+(MOONFACE[0]/512-.5)*1.70,0,3.150+(.5-MOONFACE[1]/512)*1.70))
def singer(d):
 b=B();b.bone='chest';C={}
 for f in (coat,cuffs)+((fringe,) if LOOK=='desert' else ())+(face,wave,finger)+((tie,) if d<3 else ())+(uke,rod,moon):k=len(b.f);f(b,d);C[f.__name__]=sum(len(q)-2 for q in b.f[k:])
 if ARGS[-1:]==['count']:print('RESULT',d,C)
 g=b.make('g',None,rig=ARM,sharp=50)
 return one('surfer-lullaby_LOD%d'%d,[body(d),g])
