"""Quick look. env: SHOW="0,0;3,0" (stunt,kick) VIEW="azimuth,height,distance,look-at z[,x,y]" LENS PX SPP NAME CAR=1 POSE=move:time TURN"""
exec(compile(open('build.py').read(),'build.py','exec'))
import tiers
s=bpy.context.scene
def gpu(spp):
 s.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences
 try:
  p.compute_device_type='METAL';p.get_devices()
  for d in p.devices:d.use=d.type=='METAL'
  s.cycles.device='GPU'
 except TypeError:pass
 s.cycles.samples=spp;s.cycles.use_denoising=True;s.cycles.max_bounces=4
def put(a,b,loc=O,turn=0,pose=None):
 m={}
 for n in tiers.visible(a,b):
  c=P[n].copy();bpy.context.scene.collection.objects.link(c);m[n]=c;c.hide_render=False
 for n,c in m.items():
  if P[n].parent:c.parent=m[P[n].parent.name]
 m['LP_Base'].location=loc;m['LP_Base'].rotation_mode='XYZ';m['LP_Base'].rotation_euler.z=radians(turn)
 if pose:moves.apply(m,*pose)
 return m
def hide_all():
 for o in P.values():o.hide_render=True
if __name__=='__main__':
 hide_all();gpu(int(os.getenv('SPP','16')))
 w=bpy.data.worlds.new('w');s.world=w;w.use_nodes=True;q=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground');q.inputs[0].default_value=(.60,.78,1,1);q.inputs[1].default_value=.75
 for r,e,c in(((44,0,-32),3.6,(1,.94,.84)),((60,0,60),1.0,(.8,.9,1))):l=bpy.data.lights.new('L','SUN');l.energy=e;l.color=c;l.angle=.1;o=bpy.data.objects.new('L',l);s.collection.objects.link(o);o.rotation_euler=[radians(x) for x in r]
 me=bpy.data.meshes.new('g');me.from_pydata([(-200,-200,0),(200,-200,0),(200,200,0),(-200,200,0)],[],[(0,1,2,3)]);g=bpy.data.objects.new('g',me);s.collection.objects.link(g);m_=bpy.data.materials.new('sand');m_.use_nodes=True;m_.node_tree.nodes['Principled BSDF'].inputs[0].default_value=(.72,.56,.36,1);me.materials.append(m_)
 L=[tuple(map(int,t.split(','))) for t in os.getenv('SHOW','0,0').split(';')];gap=float(os.getenv('GAP','15'));pose=os.getenv('POSE');pose=(pose.split(':')[0],float(pose.split(':')[1])) if pose else None
 MV=[(q.split(':')[0],float(q.split(':')[1])) for q in os.environ['MOVES'].split(';')] if os.getenv('MOVES') else None
 if MV:L=L*len(MV) if len(L)==1 else L
 for i,(a,b) in enumerate(L if os.getenv('ONLY')!='none' else []):q=MV[i] if MV else pose;put(a,b,X*(i-(len(L)-1)/2)*gap,float(os.getenv('TURN','0')),q)
 if os.getenv('CREW'):exec(open('crew.py').read(),globals());crew(os.environ['CREW'])
 if os.getenv('NOTOWER'):[setattr(o,'hide_render',True) for o in bpy.data.objects if o.name.startswith('LP_')]
 if os.getenv('CAR'):
  with bpy.data.libraries.load(D+'/../hero-buggy/buggy.blend') as(a,b):b.collections=['HERO BUGGY']
  s.collection.children.link(b.collections[0]);r=bpy.data.objects.new('Car',None);s.collection.objects.link(r)
  for o in b.collections[0].objects:
   if not o.parent:o.parent=r
  cx,cy,cz,ct=map(float,os.environ['CAR'].split(','));r.location=(cx,cy,cz);r.rotation_euler.z=radians(ct)
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);s.collection.objects.link(co);s.camera=co;cam.lens=float(os.getenv('LENS','50'));cam.clip_end=900
 px=int(os.getenv('PX','900'));s.render.resolution_x=int(px*float(os.getenv('ASPECT','1')));s.render.resolution_y=px
 for k,v in enumerate(os.getenv('VIEW','-28,5,34,8').split(';')):
  v=list(map(float,v.split(',')))+[0,0];az,h,di,tz,tx,ty=v[:6];t=V((tx,ty,tz));co.location=(tx+di*sin(radians(az)),ty-di*cos(radians(az)),h);co.rotation_euler=(t-co.location).to_track_quat('-Z','Y').to_euler()
  s.render.filepath=SRC+'/work/'+os.getenv('NAME','look')+(str(k) if k else '')+'.png';bpy.ops.render.render(write_still=True)
