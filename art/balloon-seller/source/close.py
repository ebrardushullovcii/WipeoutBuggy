# close.py <picture> [percent] [samples]: large pictures on a plain background, into work/<picture>.png. icon: clear background. film: close.py film <percent> <samples> <part> <parts>
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/base.py').read())
def up(n=8,hat=True,sign=True,popped=None):
 # him with his last n balloons. popped: that balloon is torn pieces
 return ('surfer-seller',)+(('seller-hat',) if hat else ('seller-hat-loose',))+(('seller-sign',) if sign and n else ())+tuple('balloon_%d'%i for i in range(9-n,9))+(('pop_%d'%popped,) if popped else ())
FALL_=up(0,False);W3=3.05
# picture: (width, height), where the camera looks, size in metres, from the side, from above, [(map, meshes, clip, frame, x, y, turn, size, height)]
SH={
 'three-looks':((1800,1240),(0,0,2.72),9.2,0,4,[('coast',up(),'Float_Fly',1,-3.2,0,8,1,0),('desert',up(),'Float_Fly',22,0,0,0,1,0),('dam',up(),'Float_Fly',44,3.2,0,-6,1,0)]),
 'one-by-one':((2700,640),(0,0,2.72),28.0,0,3,[('coast',up(8-i,popped=i or None) if i<8 else FALL_,'Float_Pop' if 0<i<7 else 'Float_Fly' if i==0 else 'Float_One' if i==7 else 'Float_Fall',(1,4,3,5,3,4,5,16,6)[i],(i-4)*W3,0,0,1,(0,.32,.32,.32,.32,.32,.32,.1,.3)[i]) for i in range(9)]),
 'face':((1400,1400),(.02,0,1.50),1.55,-12,2,[('coast',up(),'Float_Fly',1,0,0,0,1,0)]),
 'moth':((1400,1100),(.16,-.3,.92),1.0,24,10,[('coast',up(),'Float_Fly',16,0,0,0,1,0)]),
 'behind':((1400,1400),(0,0,1.15),2.6,148,12,[('coast',up(),'Float_Fly',30,0,0,0,1,0)]),
 'bunch':((1400,1300),(0,0,3.95),3.9,-16,-6,[('coast',up(),'Float_Fly',1,0,0,0,1,0)]),
 'last-one':((1300,1500),(0,0,2.75),6.0,10,2,[('coast',up(1),'Float_One',16,0,0,0,1,0)]),
 'kick':((1400,1100),(0,-.1,1.25),3.1,64,3,[('coast',up(),'Float_Kick',17,0,0,0,1,0)]),
 'landing':((1500,1000),(0,0,1.15),4.6,16,6,[('coast',FALL_,'Float_Land',26,-1.15,0,0,1,0),('coast',FALL_,'Float_Land',63,1.15,0,0,1,0)]),
 'desert-animals':((1400,1300),(0,0,3.95),4.0,-10,-4,[('desert',up(),'Float_Fly',1,0,0,0,1,0)]),
 'desert-close':((1400,1400),(.0,0,1.20),2.35,18,4,[('desert',up(),'Float_Fly',46,0,0,0,1,0)]),
 'dam-gloves':((1400,1300),(0,0,3.95),4.0,-12,-4,[('dam',up(),'Float_Fly',1,0,0,0,1,0)]),
 'dam-close':((1400,1400),(.0,0,1.20),2.35,-16,4,[('dam',up(),'Float_Fly',46,0,0,0,1,0)]),
 'icon':((1024,1024),None,None,12,2,[('coast',up(sign=False),'Float_Fly',1,0,0,0,1,0)]),
}
def story():
 # the film: every balloon, one after the other. (meshes, clip, frame, height)
 L=[(up(),'Float_Fly',f,1.2) for f in range(1,42)];h=1.2
 for i in range(1,7):
  for f in range(1,26):L.append((up(8-i,popped=i if f<9 else None),'Float_Pop',f,h-.20*smoothstep(1,25,f)))
  h-=.20
 L+=[(up(1,popped=7 if f<9 else None),'Float_Last',f,h) for f in range(1,32)]+[(up(1),'Float_One',f,h) for f in range(1,46)];z=0
 for k in range(60):
  z=h-.5*9.8*(k/30)**2
  if z<=0:break
  L.append((up(0,False,popped=8 if k<8 else None),'Float_Fall',1+k%15,z))
 return L+[(FALL_,'Float_Land',f,0) for f in range(1,86)]+[(FALL_,'Float_Land',85,0)]*20
NAME=ARGS[0];PCT=int(ARGS[1]) if len(ARGS)>1 else 50;SPP=int(ARGS[2]) if len(ARGS)>2 else 12;FILM=NAME=='film';ST=story() if FILM else []
px,look,size,az,el,L=((960,1200),(0,0,3.42),5.75,14,1,[('coast',up()+FALL_[1:]+tuple('pop_%d'%i for i in range(1,9)),'Float_Fly',1,0,0,0,1,0)]) if FILM else SH[NAME]
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.world=D.worlds.new('w');AR={}
def bring(f,names,acts):
 with D.libraries.load(f) as (a,b):b.objects=[n for n in a.objects if n in names];b.actions=[n for n in a.actions if n in acts]
 for o in b.objects:
  if o.name not in S.collection.objects:S.collection.objects.link(o)
  o.hide_viewport=False;o.hide_set(False);o.hide_render=True
 return b.objects,b.actions
def freeze(wh,names,clip_,f,x=0,y=0,turn_=0,k=1,h=0):
 if wh not in AR:
  o,_=bring(ROOT+'/%s.blend'%FILES[wh],{('balloon_'+n if n[:3]=='pop' else n)+'_LOD0' for q in L if q[0]==wh for n in q[1]}|{'surfer-crowd'},());AR[wh]=(next(q for q in o if q.type=='ARMATURE'),{q.name.split('_LOD')[0]:q for q in o if q.type=='MESH'})
 r,ms=AR[wh]
 if clip_ not in D.actions:bring(ROOT+'/balloon-seller.blend' if clip_[:5]=='Float' else ART+'/'+CROWDS['coast'],(),(clip_,))
 r.animation_data_create();r.animation_data.use_nla=False;a=D.actions[clip_];r.animation_data.action=a;r.animation_data.action_slot=a.slots[0];S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();b=r.pose.bones['board'];BD=b.matrix@b.bone.matrix_local.inverted();out=[]
 for n in names:
  pop=n[:3]=='pop';o=ms['balloon_'+n if pop else n];m=D.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg);M=I4
  if pop:M=Matrix.Translation(BD@V(r['middle_'+n[4:]]))
  if pop and FILM:M=M@Matrix.Translation((0,0,-.012*f*f))@Matrix.Scale(.75+.16*f,4)      # the pieces fly apart
  m.transform(T((x,y,h),(0,0,turn_),k)@M);out.append(m)
 return out
studio();S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.max_bounces=5
for l in [o for o in D.objects if o.type=='LIGHT']:l.rotation_euler.z+=radians(az)
def show(ms):return [o for m in ms for o in [D.objects.new('v',m)] if not COL.objects.link(o)]
out=[] if FILM else [m for q in L for m in freeze(*q)];show(out)
a,e=radians(az),radians(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));c=D.cameras.new('c');o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();c.clip_end=500;S.render.resolution_x,S.render.resolution_y=px;S.render.resolution_percentage=PCT;S.render.image_settings.file_format='PNG';S.render.filepath=WORK+'/%s.png'%(NAME if NAME!='icon' else 'icon_balloon-seller')
if NAME=='icon':
 # shorter strings, so that his face is large enough at 512 pixels
 for m in out:
  for v in m.vertices:
   if v.co.z>2.75:v.co.z-=1.25
 S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';c.type='ORTHO';R3=o.rotation_euler.to_matrix().transposed();P=[R3@v.co for m in out for v in m.vertices];lo=[min(p[i] for p in P) for i in range(3)];hi=[max(p[i] for p in P) for i in range(3)];c.ortho_scale=max(hi[0]-lo[0],hi[1]-lo[1])*1.04;o.location=R3.transposed()@V(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]+20))
else:
 k=max(1,px[1]/px[0]);c.lens=85;c.sensor_fit='HORIZONTAL';o.location=V(look)+d*size*85/36;g=D.meshes.new('floor');prof=[(-60,0),(6,0)]+[(6+9*sin(t*pi/2/10),9-9*cos(t*pi/2/10)) for t in range(1,11)]+[(15,80)];ca,sa=cos(a),sin(a);vs=[];fl=-12 if NAME in('bunch','desert-animals','dam-gloves') else 0
 for q,z in prof:
  for x in(-90,90):vs.append((x*ca-q*sa,x*sa+q*ca,z+fl))
 g.from_pydata(vs,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]);g.polygons.foreach_set('use_smooth',[True]*len(g.polygons));m=D.materials.new('paper');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.42,.47,.52,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;g.materials.append(m);COL.objects.link(D.objects.new('floor',g))
if FILM:
 i0,n=int(ARGS[3]),int(ARGS[4]);os.makedirs(WORK+'/film',exist_ok=True);S.render.use_persistent_data=True;S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95;S.cycles.max_bounces=3;S.cycles.denoising_prefilter='FAST'
 for i in range(i0,len(ST),n):
  if os.path.exists(WORK+'/film/%04d.jpg'%i):continue
  ms,cl,f,h=ST[i];q=show(freeze('coast',ms,cl,f,h=h));S.render.filepath=WORK+'/film/%04d.jpg'%i;bpy.ops.render.render(write_still=True)
  for x in q:m=x.data;D.objects.remove(x);D.meshes.remove(m)
 print('RESULT film',len(ST))
else:bpy.ops.render.render(write_still=True)
