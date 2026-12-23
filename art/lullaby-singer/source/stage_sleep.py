# For pictures on the map: towers that sleep or are awake. Used by shots/*.py
ARGS_=ARGS;exec(open(MINE+'/source/towers.py').read());exec(open(MINE+'/source/places.py').read())
def sleepy(clip_,f,mesh):
 # one frozen moment of the cap or the letters
 with D.libraries.load(MINE+'/sleep.blend') as (a,b):b.objects=[mesh,mesh.split('_')[0]];b.actions=[clip_]
 o,r=b.objects;[ACT.objects.link(x) for x in(o,r)];r.animation_data_create();r.animation_data.action=b.actions[0];r.animation_data.action_slot=b.actions[0].slots[0];S.frame_set(f);bpy.context.view_layer.update();m=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));D.batch_remove([o,r]);return m
def tower_at(k,mix,M,cap=None,zz=None,eye=None):
 # cap: (clip, frame) or None for a tower that is awake. eye: the letters turn towards this point.
 global COL
 keep=COL;COL=D.collections.new('tower');S.collection.children.link(COL);t=Tower(k);t.mix(*mix)
 for n,x in (EYES.get(k,{}) if cap else {}).items():t.by[n].matrix_basis=t.by[n].matrix_basis@Matrix.Rotation(radians(x),4,'X')
 bpy.context.view_layer.update();out=[(o.data,o.matrix_world.copy()) for o in t.on if '_FX_' not in o.name and not(cap and o.name.split('.')[0] in HIDE.get(k,[]))];C=cap_at(t,*mix) if cap else None;c=COL;COL=keep
 for m,w in out:put([m],M@w)
 drop(c)
 if cap:
  put([sleepy(cap[0],cap[1],'nightcap_LOD0')],M@C);z=(M@C).translation+V((0,0,zzz_height(C.to_scale().x)))
  if zz:put([sleepy('Zzz_Loop',zz,'zzz_LOD0')],Matrix.Translation(z)@Matrix.Rotation(atan2(eye.y-z.y,eye.x-z.x)+pi/2,4,'Z')@Matrix.Scale(ZZZ_SIZE,4))
def square(i):o=D.objects['TowerSquare_%02d'%i];c=o.matrix_world.translation;return on(c),o.matrix_world.to_euler().z
def facing(i,eye,off=0):c,a=square(i);return Matrix.Translation(c)@T(r=(0,0,degrees(atan2(eye.y-c.y,eye.x-c.x))+90+off))
