# All tiers of some towers with the cap on: sheet.py <out> <az> tower ...   7 pictures in a row: none and the first path, then the second path
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sleep.py')).read());exec(open(SRC+'/towers.py').read());exec(open(SRC+'/places.py').read())
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.world=bpy.data.worlds.new('w');collection('all');sleep_material();RIG=armature('nightcap',CAP);cap=nightcap(0,RIG).data;ZRIG=armature('zzz',ZZZ);let=zzz(0,ZRIG).data
SHOW=collection('show');AZ=float(ARGS[1]);W=float(os.getenv('W','17'));H=float(os.getenv('H','17'));row=0;LETTERS=os.getenv('ZZZ')
for k in ARGS[2:]:
 COL=bpy.data.collections['all'];t=Tower(k);low=float(os.getenv('LOW',PLACES[k]['at'][2]-6.5))
 for i,(a,b) in enumerate(eval(os.getenv('MIX','[(a,0) for a in range(7)]+[(0,b) for b in range(1,7)]'))):
  t.mix(a,b);r,c=(row,i) if i<7 else (row+1,i-(6 if not os.getenv('MIX') else 7));G=T((c*W,0,-r*H-low))@T(r=(0,0,-AZ))
  if os.getenv('SHUT'):
   for n,x in EYES.get(k,{}).items():t.by[n].matrix_basis=t.by[n].matrix_basis@Matrix.Rotation(radians(x),4,'X') if i==0 else t.by[n].matrix_basis
   bpy.context.view_layer.update()
  for o in t.on:
   if 'FX' in o.name and not os.getenv('FX'):continue
   q=bpy.data.objects.new('v',o.data);SHOW.objects.link(q);q.matrix_world=G@o.matrix_world
  M=cap_at(t,a,b);q=bpy.data.objects.new('v',cap);SHOW.objects.link(q);q.matrix_world=G@M
  if LETTERS:n,at,size,lean=place(k,a,b);q=bpy.data.objects.new('v',let);SHOW.objects.link(q);q.matrix_world=Matrix.Translation((G@M).translation+V((0,-2,zzz_height(size))))@Matrix.Scale(ZZZ_SIZE,4)
 row+=2
for o in bpy.data.collections['all'].objects:o.hide_render=True
COL=SHOW;studio();c=bpy.data.cameras.new('c');c.type='ORTHO';o=bpy.data.objects.new('c',c);SHOW.objects.link(o);S.camera=o;c.clip_end=900
K=int(os.getenv('COLS','7'));w,h=K*W,(row if K>1 else row-1)*H;px=int(os.getenv('PX','1500'));S.render.resolution_x=px if w>=h else round(px*w/h);S.render.resolution_y=round(px*h/w) if w>=h else px;c.ortho_scale=max(w,h);o.location=((K-1)*W/2,-400,-((row if K>1 else row-1)-1)*H+h/2);o.rotation_euler=(pi/2,0,0)
S.cycles.samples=int(os.getenv('SPP','8'));S.cycles.texture_limit_render='512';S.render.filepath=WORK+'/'+ARGS[0]+'.png';bpy.ops.render.render(write_still=True)
