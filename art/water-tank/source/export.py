# ---------- collections, save .blend, export .glb with the healthy state flagged visible
import json,struct
def coll(n,par=None):c=bpy.data.collections.new(n);(par or S.collection).children.link(c);return c
CC={'0123':coll('HT 0 | Always'),'012':coll('HT 1 | Until it bursts'),'01':coll('HT 2 | Healthy + damaged'),'0':coll('HT 3 | Healthy only'),'1':coll('HT 4 | Damaged only'),'12':coll('HT 5 | Damaged + critical'),'2':coll('HT 6 | Critical only'),'23':coll('HT 7 | Critical + burst'),'3':coll('HT 8 | Burst only')}
for o in OBJ:
 k=o.name.split('_')[1][1:];CC[k].objects.link(o);S.collection.objects.unlink(o)
mc=coll('HT 9 | Garage markers')
for e in EMP:mc.objects.link(e);S.collection.objects.unlink(e)
# pose table travels with the file
base['state_names']='0 healthy, 1 damaged, 2 critical, 3 burst';base['rule']='Show an object when the current state digit is in its name'
for k in range(3):base[f'state{k}_water']=f'Water_Wave local Z {LV0+LEVEL[k]:.2f}, Water_Column scale Z {(COLH+LEVEL[k])/COLH:.4f}'
for k in range(4):base[f'state{k}_needle_x_deg']=round(125-250*FULL[k],1)
base['state_tris']=json.dumps([tris(k) for k in range(4)])
for o in OBJ:o.hide_render=False;o.hide_viewport=False
show(0)
for o in bpy.context.view_layer.objects:o.select_set(False)
w=bpy.data.worlds.new('Preview sky');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.75,1,1)
l=bpy.data.lights.new('Preview sun','SUN');l.energy=4;l.color=(1,.88,.72);o=bpy.data.objects.new('Preview sun',l);S.collection.objects.link(o);o.rotation_euler=(radians(48),0,radians(-38));o.location=(0,0,45)
c=bpy.data.cameras.new('Preview');c.lens=37;o=bpy.data.objects.new('Preview',c);S.collection.objects.link(o);S.camera=o;o.location=(-22,-66,11);o.rotation_euler=(V((0,0,13))-o.location).to_track_quat('-Z','Y').to_euler();S.render.resolution_x=1600;S.render.resolution_y=1000
bpy.ops.wm.save_as_mainfile(filepath=D+'/water-tank.blend',compress=True)
for o in OBJ+EMP:o.hide_viewport=False;o.hide_set(False);o.select_set(True)
bpy.context.view_layer.objects.active=base
bpy.ops.export_scene.gltf(filepath=D+'/water-tank.glb',use_selection=True,export_yup=True,export_extras=True,export_apply=False,export_animations=False,export_image_format='AUTO')
# viewers that know KHR_node_visibility open on the healthy tank; everything else ignores the flag and loads all parts
raw_=open(D+'/water-tank.glb','rb').read();n=struct.unpack('<I',raw_[12:16])[0];js=json.loads(raw_[20:20+n]);rest=raw_[20+n:]
for nd in js['nodes']:
 p_=nd['name'].split('_')
 if len(p_)>1 and p_[1][:1]=='S' and p_[1][1:].isdigit() and ('0' not in p_[1] or 'Blink' in nd['name']):nd.setdefault('extensions',{})['KHR_node_visibility']={'visible':False}
js.setdefault('extensionsUsed',[]).append('KHR_node_visibility')
b_=json.dumps(js,separators=(',',':'),ensure_ascii=False).encode();b_+=b' '*(-len(b_)%4)
open(D+'/water-tank.glb','wb').write(b'glTF'+struct.pack('<III',2,20+len(b_)+len(rest),len(b_))+b'JSON'+b_+rest)
print('EXPORTED',flush=True)
