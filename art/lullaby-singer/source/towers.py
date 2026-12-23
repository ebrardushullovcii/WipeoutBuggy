# Finds the nine towers and what each mix of upgrades shows. Only reads the tower files. Needs kit.py
import json,re
ART=os.path.dirname(ROOT)
def _cannon(f,p):
 a={'01','02','RT'}
 if f>=2:a.add('F2')
 if p>=2:a.add('P2')
 if max(f,p)<3:a|={'03'}|({'F1'} if f else set())|({'P1'} if p else set())
 if f>=3:a|={'F3','F6' if f==6 else 'F35'}|({'F4'} if f in(4,5) else set())|({'F5'} if f>=5 else set())|({'FW'} if f==5 else set())
 if p>=3:a|={'P3','P6' if p==6 else 'P35'}|({'P4'} if p in(4,5) else set())|({'PH'} if p>=4 else set())|({'P5'} if p==5 else set())|({'PF'} if p<5 else set())
 return lambda n:re.split(r'[ _]',n)[0] in a
def _freezer(b,e):
 a={'Core','Cap','Bill'}
 for n in range(1,b+1):a|={1:{'B1','Gust'},3:{'B3','Load'}}.get(n,{'B%d'%n});a-={5:{'Gust'},6:{'B3','Load','Cap'}}.get(n,set())
 for n in range(1,e+1):a|={'E%d'%n};a-={3:{'Bill'},6:{'E3'}}.get(n,set())
 return lambda n:n.split('_')[0] in a
_J=json.load(open(ART+'/giant-fan/parts.json'))
def _fan(h,t):
 a=set(_J['core'])
 for k in ['H%d'%i for i in range(1,h+1)]+['T%d'%i for i in range(1,t+1)]:a|=set(_J['tiers'][k]['show']);a-=set(_J['tiers'][k]['hide'])
 return a.__contains__
def _table(f):t={};exec(open(ART+f,encoding='utf8').read(),t);return t
_L=_table('/lightning-tower/source/tiers.py')
FILE={'water-cannon':'water-cannon-upgrades/water-cannon-upgrades','freezer':'freezer/freezer','giant-fan':'giant-fan/giant-fan','lightning-tower':'lightning-tower/lightning-tower'}
RULE={'water-cannon':_cannon,'freezer':_freezer,'giant-fan':_fan,'lightning-tower':lambda a,b:{r[0] for r in _L['PARTS'] if r[1](a,b)}.__contains__};LIFT={}
for k_ in('decoy-tower','ramp-tower','lighthouse-tower','whirlpool-tower','lifeguard-tower'):
 t_=_table(f'/{k_}/source/tiers.py');FILE[k_]=f'{k_}/{k_}';LIFT[k_]=t_.get('lift');RULE[k_]=(lambda t:lambda a,b:set(t['visible'](a,b)).__contains__)(t_)
MIXES=[(a,b) for a in range(7) for b in range(7) if min(a,b)<=2]             # 45 pairs, of which the game allows 33
MIXES=[m for m in MIXES if max(m)<=6 and (min(m)<=2)]
class Tower:
 def __init__(s,k):
  s.k=k
  with bpy.data.libraries.load(ART+'/'+FILE[k]+'.blend') as (a,b):b.objects=[o for o in a.objects]
  s.obs=[o for o in b.objects if o.type in('MESH','EMPTY')]
  for o in b.objects:
   if o not in s.obs:bpy.data.objects.remove(o)
  for o in s.obs:COL.objects.link(o);o.hide_viewport=False;o.hide_set(False)
  s.root=[o for o in s.obs if not o.parent];s.by={re.sub(r'\.\d+$','',o.name):o for o in s.obs};s.z0=s.by['GL_Crane'].location.z if k=='lighthouse-tower' else 0
  s.rest={}
  if k=='giant-fan':s.by['GF_Yaw'].location.z=_J['yaw_z']
  bpy.context.view_layer.update();s.rest={n:o.matrix_world.copy() for n,o in s.by.items()}
 def mix(s,a,b):
  on=RULE[s.k](a,b);s.on=[]
  if s.k=='giant-fan':s.by['GF_Yaw'].location.z=_J['yaw_z_tailwind2'] if b>=2 else _J['yaw_z']
  if s.k=='lighthouse-tower':s.by['GL_Crane'].location.z=s.z0+LIFT[s.k](a,b)
  for n,o in s.by.items():
   if o.type=='MESH':
    v=bool(on(n)) and '_LOD' not in n and '_Col_' not in n;o.hide_render=o.hide_viewport=not v
    if v:s.on.append(o)
  bpy.context.view_layer.update();return s
def cap_at(t,a,b):
 # the cap's place in the world for a loaded tower. The places are written down for the tower as it lies in its file
 n,at,size,lean=place(t.k,a,b);return t.by[n].matrix_world@t.rest[n].inverted()@T(at,(lean[0],lean[1],0),size)
