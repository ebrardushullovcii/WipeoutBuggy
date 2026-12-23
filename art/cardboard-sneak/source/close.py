# close.py <picture> [percent] [samples]: large pictures on a plain background, into work/<picture>.png. icon: clear background
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/base.py').read())
M=('surfer-sneak','sneak-cutout')
# picture: (width, height), where the camera looks, size in metres, from the side, from above, [(map, meshes, clip, frame, x, y, turn, size)]
SH={
 'three-looks':((1800,900),(.12,0,1.36),7.1,0,5,[('coast',M,'Sneak_Run',4,-2.35,0,8,1),('desert',M,'Sneak_Run',10,0.05,0,0,1),('dam',M,'Sneak_Run',16,2.40,0,-6,1)]),
 'three-backs':((1800,900),(-.08,0,1.36),7.1,180,7,[('coast',M,'Sneak_Run',4,2.35,0,8,1),('desert',M,'Sneak_Run',10,0,0,0,1),('dam',M,'Sneak_Run',16,-2.40,0,-6,1)]),
 'peek':((1400,1400),(.02,0,1.40),3.35,-6,4,[('coast',M,'Sneak_Freeze',48,0,0,0,1)]),
 'face':((1400,1400),(0,0,1.52),1.30,-16,3,[('coast',('surfer-sneak',),'Sneak_Shame',5,0,0,0,1)]),
 'eyes-and-hands':((1400,1400),(0,-.5,1.30),1.75,-10,2,[('coast',M,'Sneak_Run',1,0,0,0,1)]),
 'back':((1400,1400),(0,0,1.42),3.05,162,9,[('coast',M,'Sneak_Run',4,0,0,0,1)]),
 'side':((1400,1400),(0,-.2,1.35),3.2,82,4,[('coast',M,'Sneak_Run',4,0,0,0,1)]),
 'caught':((1400,1200),(0,-.95,.75),3.7,38,14,[('coast',M,'Sneak_Caught',40,0,0,0,1)]),
 'shame':((1400,1400),(0,0,.98),2.45,-18,4,[('coast',('surfer-sneak',),'Sneak_Shame',5,0,0,0,1)]),
 'attack':((1400,1200),(0,-.45,1.35),3.6,60,5,[('coast',M,'Sneak_Attack',18,0,0,0,1)]),
 'down':((1400,1200),(.14,0,1.0),4.6,0,14,[('coast',('surfer-sneak',),'Sneak_Down',14,-1.35,0,0,1),('coast',('surfer-sneak',),'Sneak_Down',73,-.05,0,0,1)]),
 'desert-peek':((1400,1400),(.02,0,1.30),3.25,-6,4,[('desert',M,'Sneak_Freeze',48,0,0,0,1)]),
 'dam-peek':((1400,1400),(.02,0,1.30),3.25,-6,4,[('dam',M,'Sneak_Freeze',48,0,0,0,1)]),
 'icon':((1024,1024),None,None,-8,3,[('coast',M,'Sneak_Freeze',48,0,0,0,1)]),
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
 if clip_ not in D.actions:bring(ROOT+'/cardboard-sneak.blend' if clip_.startswith('Sneak') else ART+'/'+CROWDS['coast'],(),(clip_,))
 for n in names:
  if n not in ms:
   o,_=bring(ART+'/'+CROWDS[wh],(n+'_LOD0',),());ms[n]=o[0];o[0].parent=r
   for q in o[0].modifiers:q.object=r
 r.animation_data_create();r.animation_data.use_nla=False;a=D.actions[clip_];r.animation_data.action=a;r.animation_data.action_slot=a.slots[0];S.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 for n in names:m=D.meshes.new_from_object(ms[n].evaluated_get(dg),depsgraph=dg);m.transform(T((x,y,0),(0,0,turn_),k));out.append(m)
studio();S.render.engine='CYCLES';S.cycles.samples=SPP;S.cycles.max_bounces=5
for l in [o for o in D.objects if o.type=='LIGHT']:l.rotation_euler.z+=radians(az)
for m in out:COL.objects.link(D.objects.new('v',m))
a,e=radians(az),radians(el);d=V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)));c=D.cameras.new('c');o=D.objects.new('c',c);COL.objects.link(o);S.camera=o;o.rotation_euler=d.to_track_quat('Z','Y').to_euler();c.clip_end=500;S.render.resolution_x,S.render.resolution_y=px;S.render.resolution_percentage=PCT;S.render.image_settings.file_format='PNG';S.render.filepath=WORK+'/%s.png'%(NAME if NAME!='icon' else 'icon_cardboard-sneak')
if NAME=='icon':
 S.render.film_transparent=True;S.render.image_settings.color_mode='RGBA';c.type='ORTHO';R3=o.rotation_euler.to_matrix().transposed();P=[R3@v.co for m in out for v in m.vertices];lo=[min(p[i] for p in P) for i in range(3)];hi=[max(p[i] for p in P) for i in range(3)];c.ortho_scale=max(hi[0]-lo[0],hi[1]-lo[1])*1.04;o.location=R3.transposed()@V(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,hi[2]+20))
else:
 c.lens=85;o.location=V(look)+d*size*85/36;g=D.meshes.new('floor');n=48;prof=[(-60,0),(6,0)]+[(6+9*sin(t*pi/2/10),9-9*cos(t*pi/2/10)) for t in range(1,11)]+[(15,80)];ca,sa=cos(a),sin(a);vs=[]
 for q,z in prof:
  for x in(-90,90):vs.append((x*ca-q*sa,x*sa+q*ca,z))
 g.from_pydata(vs,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(prof)-1)]);g.polygons.foreach_set('use_smooth',[True]*len(g.polygons));m=D.materials.new('paper');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.50,.42,.34,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.9;g.materials.append(m);COL.objects.link(D.objects.new('floor',g))
bpy.ops.render.render(write_still=True)
