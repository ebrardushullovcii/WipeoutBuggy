# close.py <picture> [percent] [samples]: large pictures on a plain background, into work/<picture>.png. icon: clear background
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/base.py').read())
M=('surfer-mum','mum-stuff');PO=('gear-pot',);WI=('gear-wings',)
# picture: (width, height), map of the background, where the camera looks, size in metres, from the side, from above, [(map, meshes, clip, frame, x, y, turn, size)]
SH={
 'three-looks':((1800,900),(.27,0,1.10),6.7,0,6,[('coast',M,'Mum_Run',4,-2.0,0,14,1),('desert',M,'Mum_Dress',1,0.05,0,18,1),('dam',M,'Mum_Run',10,2.05,0,14,1)]),
 'face':((1400,1400),(.02,0,1.52),1.25,-14,2,[('coast',M,'Mum_Dress',1,0,0,0,1)]),
 'hat':((1400,1000),(0,0,1.75),2.35,152,34,[('coast',M,'Mum_Run',4,0,0,0,1)]),
 'bag':((1400,1200),(.86,-.2,.80),1.45,42,14,[('coast',M,'Mum_Dress',1,0,0,0,1)]),
 'slippers':((1400,1000),(0,-.05,.30),1.15,24,14,[('coast',('surfer-mum',),'Mum_Dress',1,0,0,0,1)]),
 'desert-face-and-cream':((1400,1200),(.42,-.1,1.17),2.05,26,6,[('desert',M,'Mum_Dress',1,0,0,0,1)]),
 'dam-raincoat':((1400,1400),(.34,0,1.05),2.75,18,5,[('dam',M,'Mum_Dress',1,0,0,0,1)]),
 'dam-bag':((1400,1200),(.86,-.2,.85),1.5,42,12,[('dam',M,'Mum_Dress',1,0,0,0,1)]),
 'spit':((1400,1200),(.0,-.75,1.35),3.2,62,5,[('coast',M,'Mum_Spit',38,0,0,0,1.25),('coast',('surfer-kip',),'Idle',20,-.22,-1.80,165,1)]),
 'handbag':((1400,1200),(.27,-.48,1.15),3.15,-52,6,[('coast',M,'Mum_Attack',19,0,0,0,1)]),
 'beaten':((1400,1200),(.32,.2,.86),2.6,14,10,[('coast',('surfer-mum','mum-wears'),'Mum_Down',62,0,0,0,1)]),
 'gear-coast':((1800,900),(.22,0,1.10),5.1,0,6,[('coast',('surfer-coco',)+WI,'Run',5,-1.6,0,18,1),('coast',('surfer-finn',)+WI+PO,'Run',11,0,0,14,1),('coast',('surfer-luna',)+WI+PO,'Idle',20,1.55,0,10,1)]),
 'gear-dam':((1800,900),(.25,0,1.17),5.3,0,6,[('dam',('surfer-coco',)+WI,'Run',5,-1.6,0,18,1),('dam',('surfer-kip',)+WI+PO,'Run',11,0,0,14,1),('dam',('surfer-june',)+WI+PO,'Idle',20,1.55,0,10,1)]),
 'icon':((1024,1024),None,None,18,4,[('coast',M,'Mum_Dress',1,0,0,0,1)]),
}
NAME=ARGS[0];PCT=int(ARGS[1]) if len(ARGS)>1 else 50;SPP=int(ARGS[2]) if len(ARGS)>2 else 12;px,look,size,az,el,L=SH[NAME];bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.world=D.worlds.new('w');out=[];AR={}
def bring(f,names,acts):
 with D.libraries.load(f) as (a,b):b.objects=[n for n in a.objects if n in names];b.actions=[n for n in a.actions if n in acts]
 for o in b.objects:
  if o.name not in S.collection.objects:S.collection.objects.link(o)
  o.hide_viewport=False;o.hide_set(False);o.hide_render=True
 return b.objects,b.actions
for wh,names,clip_,f,x,y,turn_,k in L:
 if wh not in AR:
  o,_=bring(ROOT+'/%s.blend'%FILES[wh],{n+'_LOD0' for q in L for n in q[1]}|{'surfer-crowd'},());AR[wh]=(next(q for q in o if q.type=='ARMATURE'),{q.name.split('_LOD')[0]:q for q in o if q.type=='MESH'})
 r,ms=AR[wh]
 if clip_ not in D.actions:bring(ROOT+'/worried-mum.blend' if clip_.startswith('Mum') else ART+'/'+CROWDS['coast'],(),(clip_,))
 for n in names:
  if n not in ms:
   o,_=bring(ART+'/'+CROWDS[wh],(n+'_LOD0',),());ms[n]=o[0];o[0].parent=r
   for q in o[0].modifiers:q.object=r
 r.animation_data_create();r.animation_data.use_nla=False;a=D.actions[clip_];r.animation_data.action=a;r.animation_data.action_slot=a.slots[0];S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for n in names:m=D.meshes.new_from_object(ms[n].evaluated_get(dg),depsgraph=dg);m.transform(T((x,y,0),(0,0,turn_),k));out.append(m)
studio();S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.max_bounces=5
for l in [o for o in D.objects if o.type=='LIGHT']:l.rotation_euler.z+=radians(az)
for m in out:COL.objects.link(D.objects.new('v',m))
a,e=radians(az),radians(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));c=D.cameras.new('c');o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();c.clip_end=500;S.render.resolution_x,S.render.resolution_y=px;S.render.resolution_percentage=PCT;S.render.image_settings.file_format='PNG';S.render.filepath=WORK+'/%s.png'%(NAME if NAME!='icon' else 'icon_worried-mum')
if NAME=='icon':
 S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';c.type='ORTHO';R3=o.rotation_euler.to_matrix().transposed();P=[R3@v.co for m in out for v in m.vertices];lo=[min(p[i] for p in P) for i in range(3)];hi=[max(p[i] for p in P) for i in range(3)];c.ortho_scale=max(hi[0]-lo[0],hi[1]-lo[1])*1.04;o.location=R3.transposed()@V(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]+20))
else:
 c.lens=85;o.location=V(look)+d*size*85/36;g=D.meshes.new('floor');n=48;prof=[(-60,0),(6,0)]+[(6+9*sin(t*pi/2/10),9-9*cos(t*pi/2/10)) for t in range(1,11)]+[(15,80)];ca,sa=cos(a),sin(a);vs=[]
 for q,z in prof:
  for x in(-90,90):vs.append((x*ca-q*sa,x*sa+q*ca,z))
 g.from_pydata(vs,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]);g.polygons.foreach_set('use_smooth',[True]*len(g.polygons));m=D.materials.new('paper');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.50,.42,.34,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;g.materials.append(m);COL.objects.link(D.objects.new('floor',g))
bpy.ops.render.render(write_still=True)
