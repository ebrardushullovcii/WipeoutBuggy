# All 108 tier pictures and the 9 plain towers: one camera, one light, one scale. Reads the tower files, never writes to them.
# TOWERS="cannon freezer" ONLY="a1 b6" RESUME=1 (skip what is there) PX=256 SPP=8 blender -b -t 3 -P towers.py -> ../work/towers/<tower>-<tier>.png and <tower>-<tier>-new.png (mask of what this tier adds). The five later towers also get <tower>-<tier>-all.png, the same parts as if nothing stood in front of them
import os,json
exec(open(os.path.dirname(os.path.abspath(__file__))+'/common.py').read())
OUT=os.path.dirname(HERE)+'/work/towers';os.makedirs(OUT,exist_ok=True)
FILE={'cannon':'water-cannon-upgrades/water-cannon-upgrades','freezer':'freezer/freezer','gusto':'giant-fan/giant-fan','livewire':'lightning-tower/lightning-tower'}
exec(open(HERE+'/towers_frame.py',encoding='utf8').read())
AZ,EL=-32,8   # view. What each picture covers is in towers_frame.py
def cannon(f,p):
 a={'01','02','RT'}
 if f>=2:a.add('F2')
 if p>=2:a.add('P2')
 if max(f,p)<3:a|={'03'}|({'F1'} if f else set())|({'P1'} if p else set())
 if f>=3:a|={'F3','F6' if f==6 else 'F35'}|({'F4'} if f in(4,5) else set())|({'F5'} if f>=5 else set())|({'FW'} if f==5 else set())
 if p>=3:a|={'P3','P6' if p==6 else 'P35'}|({'P4'} if p in(4,5) else set())|({'PH'} if p>=4 else set())|({'P5'} if p==5 else set())|({'PF'} if p<5 else set())
 return lambda n:re.split(r'[ _]',n)[0] in a
def freezer(b,e):
 a={'Core','Cap','Bill'}
 for n in range(1,b+1):a|={1:{'B1','Gust'},3:{'B3','Load'}}.get(n,{'B%d'%n});a-={5:{'Gust'},6:{'B3','Load','Cap'}}.get(n,set())
 for n in range(1,e+1):a|={'E%d'%n};a-={3:{'Bill'},6:{'E3'}}.get(n,set())
 return lambda n:n.split('_')[0] in a
_J=json.load(open(ART+'/giant-fan/parts.json'))
def gusto(h,t):
 a=set(_J['core'])
 for k in ['H%d'%i for i in range(1,h+1)]+['T%d'%i for i in range(1,t+1)]:a|=set(_J['tiers'][k]['show']);a-=set(_J['tiers'][k]['hide'])
 return lambda n:n in a
_L={};exec(open(ART+'/lightning-tower/source/tiers.py').read(),_L)
def livewire(s,o):a={r[0] for r in _L['PARTS'] if r[1](s,o)};return lambda n:n in a
RULE=dict(cannon=cannon,freezer=freezer,gusto=gusto,livewire=livewire);LIFT={}
def newer(k):
 # the five later towers bring their own table of parts: source/tiers.py, first path first
 t={};exec(open(f'{ART}/{k}-tower/source/tiers.py',encoding='utf8').read(),t);FILE[k]=f'{k}-tower/{k}-tower';LIFT[k]=t.get('lift');RULE[k]=lambda a,b:set(t['visible'](a,b)).__contains__
for k in NEWER:newer(k)
import re
TIERS=['0']+['a%d'%i for i in range(1,7)]+['b%d'%i for i in range(1,7)]
pair=lambda t:(0,0) if t=='0' else (int(t[1]),0) if t[0]=='a' else (0,int(t[1]))
begin();cam=stage();s=bpy.context.scene;s.render.resolution_x=s.render.resolution_y=int(os.getenv('PX','1024'));c=cam.data;v=view(AZ,EL);cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler();up=cam.rotation_euler.to_matrix()@Y
c.clip_end=1000
s.cycles.transparent_max_bounces=16;s.cycles.texture_limit_render='2048'
for k in (os.getenv('TOWERS') or ' '.join(FILE)).split():
 SIZE,LOW=frame(k);cam.location=up*(SIZE/2+LOW)+v*(SIZE/(36/85))
 with bpy.data.libraries.load(ART+'/'+FILE[k]+'.blend') as (a,b):b.objects=[o for o in a.objects]
 obs=[o for o in b.objects if o.type in('MESH','EMPTY')]
 for o in obs:s.collection.objects.link(o);o.hide_viewport=False
 BEAM=[o for o in obs if k in NEWER and 'FX_Beam' in o.name];GLASS=[m.node_tree.nodes['Principled BSDF'].inputs['Alpha'] for m in {q for o in obs if o.type=='MESH' for q in o.data.materials} if k in NEWER and m.name.endswith('_Glass')]
 for o in BEAM:o.scale.z*=.72   # the beams of Big Phony's spotlights would leave the picture
 M=[o for o in obs if o.type=='MESH'];y0=next((o for o in obs if o.name=='GF_Yaw'),None);crane=next((o for o in obs if o.name=='GL_Crane'),None);z0=crane and crane.location.z
 for t in (os.getenv('ONLY') or ' '.join(TIERS)).split():
  if os.getenv('RESUME') and os.path.exists(f'{OUT}/{k}-{t}'+('-new.png' if t!='0' else '.png')):continue
  x=pair(t);on=RULE[k](*x);n=int(t[-1]);was=RULE[k](*pair(t[0]+str(n-1))) if n>1 else RULE[k](0,0)
  if y0:y0.location.z=_J['yaw_z_tailwind2'] if x[1]>=2 else _J['yaw_z']
  if crane:crane.location.z=z0+LIFT[k](*x)   # her last tiers lift the head off the shaft
  for o in M:o.hide_render=not on(o.name);o.is_holdout=False
  bpy.context.view_layer.update();s.render.filepath=f'{OUT}/{k}-{t}.png';bpy.ops.render.render(write_still=True);print('OUT',k,t,flush=True)
  if n:
   # what this tier adds: everything older becomes a hole, so only the new parts stay visible
   for o in M:o.is_holdout=on(o.name) and was(o.name)
   # light beams get no edge, and glass counts as solid, so its edge runs once around it
   for o in BEAM:o.hide_render=True
   A=[i.default_value for i in GLASS]
   for i in GLASS:i.default_value=1
   q=(s.cycles.samples,s.cycles.max_bounces,s.render.resolution_percentage);s.cycles.samples=4;s.cycles.max_bounces=0;s.render.filepath=f'{OUT}/{k}-{t}-new.png';bpy.ops.render.render(write_still=True)
   if k in NEWER:
    for o in M:o.hide_render=o.hide_render or o.is_holdout
    s.render.filepath=f'{OUT}/{k}-{t}-all.png';bpy.ops.render.render(write_still=True)
   s.cycles.samples,s.cycles.max_bounces,_=q
   for i,x in zip(GLASS,A):i.default_value=x
 for o in list(b.objects):bpy.data.objects.remove(o,do_unlink=True)
