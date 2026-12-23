# Poses the six crowd surfers for a still and gives them faces. Reads surfers/crowd, never writes to it. Loaded by stickers.py after icons/source/common.py.
# person('kip', aim={bone:(x,y,z)}, turn={bone:(rx,ry,rz)}, mouth='oh', eyes='wide', look=(x,z), brow=(tilt,lift), M=matrix)
#   aim points a bone in a direction of the model (faces -Y, his left is +X, Z up). turn bends it around the model's axes. turn runs first.
import bmesh,numpy as np
LOOKS={'kip':(0,0,1.5),'coco':(2048,0,1),'finn':(2048,1024,1),'luna':(2048,2048,1),'bo':(2048,3072,1),'june':(0,2048,1)}   # face picture on the shared 4096 picture: corner and scale
_C={};ORDER=['root','pelvis','spine','chest','neck','head']+[b+'.'+s for s in 'LR' for b in('clavicle','upperarm','forearm','hand','thigh','calf','foot')]
def crowd():
 if 'rig' not in _C:
  with bpy.data.libraries.load(ART+'/surfers/crowd/surfer-crowd.blend') as (a,b):b.objects=[o for o in a.objects if o.endswith('_LOD0') or o=='surfer-crowd']
  for o in b.objects:bpy.context.scene.collection.objects.link(o);o.hide_render=True;_C[o.name.replace('surfer-','').replace('_LOD0','')]=o
  _C['rig']=_C.pop('crowd');_C['rig'].animation_data_clear()
  m=_C['kip'].data.materials[0];im=next(n.image for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image.size[0]==4096);w=4096;a=np.empty(w*w*4,np.float32);im.pixels.foreach_get(a);_C['pix']=np.uint8(a.reshape(w,w,4)[::-1,:,:3]*255+.5)
 return _C
def face(look,mouth):
 # the middle 512 px of the painted face, twice as large, with the smile healed away and another mouth. Clear skin all around it
 k=('face',look,mouth)
 if k in _C:return _C[k]
 from PIL import Image,ImageDraw,ImageFilter
 x,y,s=LOOKS[look];p=Image.fromarray(_C['pix'][y:y+int(512*s),x+int(256*s):x+int(768*s)]).resize((1024,1024),Image.LANCZOS)
 m=Image.new('L',(1024,1024));ImageDraw.Draw(m).ellipse((512-262,800-150,512+262,800+140),fill=255);H=np.asarray(m.resize((128,128)))>20
 q=np.asarray(p.resize((128,128),Image.LANCZOS)).astype(np.float32);q=q.copy();q[H]=q[~H].mean(0)
 for _ in range(1500):
  z=np.pad(q,((1,1),(1,1),(0,0)),'edge');z=(z[:-2,1:-1]+z[2:,1:-1]+z[1:-1,:-2]+z[1:-1,2:])/4;q[H]=z[H]
 p.paste(Image.fromarray(np.uint8(q)).resize((1024,1024),Image.BICUBIC),(0,0),m.filter(ImageFilter.GaussianBlur(9)))
 S=3;L=p.resize((1024*S,)*2,Image.BICUBIC);d=ImageDraw.Draw(L);lip={'coco':'#5e2118','bo':'#6e2f1a'}.get(look,'#a8412c');dark,teeth,tong='#431424','#fff8e4','#ff6d72';sc=lambda P:[(a*S,b*S) for a,b in P]
 def poly(P,c):d.polygon(sc(P),fill=c)
 def blob(cx,cy,rx,ry,e=2.4,n=80):return [(cx+rx*copysign(abs(cos(t))**(2/e),cos(t)),cy+ry*copysign(abs(sin(t))**(2/e),sin(t))) for t in(tau*i/n for i in range(n))]
 def inside(P,f):
  M=Image.new('L',L.size);ImageDraw.Draw(M).polygon(sc(P),fill=255);T_=L.copy();f(ImageDraw.Draw(T_));L.paste(T_,(0,0),M)
 el=lambda a,b,c,e:tuple(v*S for v in(a,b,c,e))
 if mouth=='oh':
  poly(blob(512,806,84,100,2),lip);P=blob(512,806,70,86,2);poly(P,dark);inside(P,lambda g:(g.ellipse(el(512-60,846,512+60,960),fill=tong),g.rectangle(el(512-50,690,512+50,742),fill=teeth)))
 elif mouth=='yell':      # wide open, corners down
  f=lambda o:[(512+(172+o)*u,770-(70+o)*(1-abs(u)**2.2)+0) for u in np.linspace(-1,1,40)]+[(512+(172+o)*u,770+ (96+o)*(1-abs(u)**3.2)) for u in np.linspace(1,-1,40)]
  poly(f(14),lip);P=f(0);poly(P,dark);inside(P,lambda g:(g.ellipse(el(512-96,816,512+96,960),fill=tong),g.polygon(sc([(512+150*u,690+38*(abs(u)**2)-10) for u in np.linspace(-1,1,20)]+[(512+150*u,742+34*(abs(u)**2)) for u in np.linspace(1,-1,20)]),fill=teeth)))
 elif mouth=='joy':       # huge open grin
  f=lambda o:[(512+(196+o)*u,726-o+34*(1-u*u)) for u in np.linspace(-1,1,40)]+[(512+(196+o)*u,726+(176+o)*(1-abs(u)**2.4)) for u in np.linspace(1,-1,40)]
  poly(f(12),lip);P=f(0);poly(P,dark);inside(P,lambda g:(g.ellipse(el(512-100,838,512+100,980),fill=tong),g.polygon(sc([(512+184*u,722+34*(1-u*u)) for u in np.linspace(-1,1,20)]+[(512+176*u,732+66*(1-u*u)) for u in np.linspace(1,-1,20)]),fill=teeth)))
 elif mouth=='grit':      # chattering teeth
  P0=blob(512,800,182,72,3.4);poly(P0,lip);P=blob(512,800,170,60,3.4);poly(P,dark);Q=blob(512,800,158,48,3.4);poly(Q,teeth)
  Z=[(512-170+340*i/12,800+(11 if i%2 else -11)) for i in range(13)];d.line(sc(Z),fill=dark,width=11*S,joint='curve')
  for i in range(-2,3):d.line(sc([(512+i*56,745),(512+i*56,856)]),fill=dark,width=7*S)
 elif mouth=='wavy':
  Z=[(512-160+320*t,806+22*sin(t*tau*2.2)) for t in np.linspace(0,1,60)];d.line(sc(Z),fill=dark,width=20*S,joint='curve')
  for q_ in(Z[0],Z[-1]):d.ellipse(el(q_[0]-10,q_[1]-10,q_[0]+10,q_[1]+10),fill=dark)
 r=np.asarray(L.resize((1024,1024),Image.LANCZOS));im=bpy.data.images.new('face',1024,1024);im.pixels.foreach_set((np.dstack([r,np.full((1024,1024),255,np.uint8)])[::-1].astype(np.float32)/255).ravel());im.update()
 base_=_C['kip'].data.materials[0];mt=base_.copy();nt=mt.node_tree;t=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.image.size[0]==4096);t.image=im;u=nt.nodes.new('ShaderNodeUVMap');u.uv_map='FaceUV';nt.links.new(u.outputs[0],t.inputs[0]);_C[k]=mt;return mt
def islands(bm):
 seen=set();L=[]
 for v in bm.verts:
  if v in seen:continue
  st=[v];c=[];seen.add(v)
  while st:
   a=st.pop();c.append(a)
   for e in a.link_edges:
    w=e.other_vert(a)
    if w not in seen:seen.add(w);st.append(w)
  L.append(c)
 return L
def person(look,aim={},turn={},mouth=None,eyes=None,look_at=(0,0),pupil=1,brow=(0,0),M=I4,head=1.18,hands=1.15,roll={},clip_=None,name='P',gaze=None):
 C=crowd();rig=C['rig'];src=C[look];me=src.data.copy();ob=bpy.data.objects.new(name,me);S_=bpy.context.scene;S_.collection.objects.link(ob)
 for g in src.vertex_groups:ob.vertex_groups.new(name=g.name)
 bm=bmesh.new();bm.from_mesh(me);dl=bm.verts.layers.deform.active;gi=src.vertex_groups['board'].index
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if v[dl].get(gi,0)>.5],context='VERTS')
 uvl=bm.loops.layers.uv.active;fu=bm.loops.layers.uv.new('FaceUV');fx,fy,fs=LOOKS[look];Is=islands(bm);extra=[]
 mid=lambda c:V([(min(v.co[k] for v in c)+max(v.co[k] for v in c))/2 for k in range(3)])
 ball={}
 for c in Is:
  m=mid(c)
  if len(c)==130 and abs(m.x)>.06 and 1.45<m.z<1.65:ball[1 if m.x>0 else -1]=(m,V([max(abs(v.co[k]-m[k]) for v in c) for k in range(3)]))
 for c in Is:
  n=len(c);m=mid(c)
  if m.z<1.3 or m.y>-.05:
   if not(n==240 and m.z>1.3):continue
  if n==240 and mouth:
   for f in {f for v in c for f in v.link_faces}:
    U=[((l[uvl].uv.x*4096-fx)/fs,((1-l[uvl].uv.y)*4096-fy)/fs) for l in f.loops]
    if all(256<=a<=768 and 0<=b<=512 for a,b in U):
     f.material_index=1
     for l,(a,b) in zip(f.loops,U):l[fu].uv=((a-256)/512,1-b/512)
  if n==64 and 1.48<m.z<1.6 and m.y<-.33:      # iris cap: slides over the flat eyeball, look_at in metres
   s=1 if m.x>0 else -1;e=1 if eyes=='wide' else 0;c0,r=ball[s];surf=lambda x,z,g:c0.y-r.y*(1+.02*g)*sqrt(max(.02,1-((x-c0.x)/(r.x*(1+.10*g)))**2-((z-c0.z)/(r.z*(1+.14*g)))**2))
   for v in c:
    if eyes in('shut','happy','spiral'):v.co=m+V((0,.12,0));continue
    x,z=m.x+(v.co.x-m.x)*pupil+look_at[0],m.z+(v.co.z-m.z)*pupil+look_at[1];v.co=V((x,surf(x,z,e)+v.co.y-surf(v.co.x,v.co.z,0)-.002,z))
  if n==130 and abs(m.x)>.06 and eyes in('shut','happy','spiral','wide'):
   s=1 if m.x>0 else -1;lo=min(v.co.y for v in c)
   if eyes in('shut','happy'):
    for v in c:
     v.co=m+(v.co-m)*1.04
     for l in v.link_loops:l[uvl].uv=((fx+330*fs)/4096,1-(fy+180*fs)/4096)
   if eyes=='wide':
    for v in c:v.co=m+V(((v.co.x-m.x)*1.10,(v.co.y-m.y)*1.02,(v.co.z-m.z)*1.14))
   extra.append((s,V((m.x,lo,m.z))))
  if n==78 and eyes:      # dark liner
   for v in c:v.co=m+V(((v.co.x-m.x)*1.10,v.co.y-m.y,(v.co.z-m.z)*1.14)) if eyes=='wide' else v.co if eyes=='spiral' else m+V((0,.12,0))
  # brows: 45 or 40 points lying above an eye
  if n in(45,40) and 1.56<m.z<1.70 and m.y<-.30 and abs(m.x)<.16:
   s=1 if m.x>0 else -1;R3=Matrix.Rotation(radians(brow[0])*s,3,'Y')
   for v in c:v.co=m+R3@(v.co-m)+V((0,-.008,brow[1]))
 bm.to_mesh(me);bm.free()
 if mouth:me.materials.append(face(look,mouth))
 # pose
 for p in rig.pose.bones:p.matrix_basis=I4.copy();p.rotation_mode='QUATERNION'
 if clip_:
  A=C.get(('act',clip_[0]))
  if not A:
   with bpy.data.libraries.load(ART+'/surfers/crowd/surfer-crowd.blend') as (a,b):b.actions=[clip_[0]]
   A=C['act',clip_[0]]=b.actions[0]
  rig.animation_data_create();rig.animation_data.use_nla=False;rig.animation_data.action=A;rig.animation_data.action_slot=A.slots[0];S_.frame_set(clip_[1]);keep={p.name:p.matrix_basis.copy() for p in rig.pose.bones};rig.animation_data_clear()
  for p in rig.pose.bones:p.matrix_basis=keep[p.name]
 for b in ORDER:
  p=rig.pose.bones[b]
  if b in turn:
   m=p.bone.matrix_local.to_3x3();p.rotation_quaternion=(m.transposed()@Euler([radians(a) for a in turn[b]]).to_matrix()@m).to_quaternion()
  if b in aim or b in roll:
   bpy.context.view_layer.update();W=p.matrix.copy();h=W.translation.copy();ax=(W.to_3x3()@Y).normalized();q=ax.rotation_difference(V(aim[b]).normalized()) if b in aim else Matrix.Identity(3).to_quaternion()
   R4=q.to_matrix().to_4x4()
   if b in roll:R4=Matrix.Rotation(radians(roll[b]),4,(V(aim[b]) if b in aim else ax).normalized())@R4
   p.matrix=Matrix.Translation(h)@R4@W.to_quaternion().to_matrix().to_4x4()
  if b=='head':
   if gaze:      # where the face looks and where the top of the head points
    bpy.context.view_layer.update();f,u=V(gaze[0]).normalized(),V(gaze[1]);u=(u-f*u.dot(f)).normalized();p.matrix=Matrix.Translation(p.matrix.translation)@(Matrix(((-f).cross(u),-f,u)).transposed()@p.bone.matrix_local.to_3x3()).to_4x4()
   p.scale=(head,)*3
  if b.startswith('hand'):p.scale=(hands,)*3
 bpy.context.view_layer.update()
 md=ob.modifiers.new('rig','ARMATURE');md.object=rig;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();out=bpy.data.meshes.new_from_object(ob.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
 hm=rig.pose.bones['head'].matrix@rig.pose.bones['head'].bone.matrix_local.inverted();spots={q.name:(M@q.head,M@q.tail) for q in rig.pose.bones}
 ob.modifiers.clear();ob.data=out;ob.matrix_world=M;made=[ob]
 # drawn eyes: closed lines or spirals, in head space
 if extra and eyes!='wide':
  b=B()
  for s,c in extra:
   c=c+V((0,-.012,0))
   if eyes=='spiral':
    pts=[c+V((s*(.008+.0085*t)*cos(t),0,(.008+.0095*t)*sin(t))) for t in np.linspace(0,tau*1.25,26)];pts=[q+V((0,.55*((q.x-c.x)**2+(q.z-c.z)**2)/.09,0)) for q in pts];b.tube(pts,.0115,'ink',6)
   else:
    w=.066;k=-1 if eyes=='shut' else 1
    b.tube([c+V((w*u,.075*u*u,k*.034*(1-u*u)-.004*k)) for u in np.linspace(-1,1,9)],[.006]+[.0135]*7+[.006],'ink',6)
  e=b.make(name+'_eyes',col=S_.collection);e.matrix_world=M@hm;made.append(e)
 ob['spots']=1;return made,spots,M@hm
