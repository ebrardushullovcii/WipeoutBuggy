"""Bring one finished tower into a scene at any legal pair of tiers. Rules come from each tower's own tables."""
import bpy,os,json
from importlib import util
ART=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
def table(path,name):
 spec=util.spec_from_file_location(name,os.path.join(ART,path));m=util.module_from_spec(spec);spec.loader.exec_module(m);return m
cannon=table('water-cannon-upgrades/source/tiers.py','cannon_tiers')
wire=table('lightning-tower/source/tiers.py','wire_tiers')
fan=json.load(open(os.path.join(ART,'giant-fan/parts.json')))
def frost(b,e):
 on={'Core','Cap','Bill'}
 for k,(show,hide) in enumerate([(['B1','Gust'],[]),(['B2'],[]),(['B3','Load'],[]),(['B4'],[]),(['B5'],['Gust']),(['B6'],['B3','Load','Cap'])],1):
  if b>=k:on|=set(show);on-=set(hide)
 for k,(show,hide) in enumerate([(['E1'],[]),(['E2'],[]),(['E3'],['Bill']),(['E4'],[]),(['E5'],[]),(['E6'],['E3'])],1):
  if e>=k:on|=set(show);on-=set(hide)
 return on
def breeze(h,t):
 on=set(fan['core'])
 for p,n in (('H',h),('T',t)):
  for k in range(1,n+1):
   q=fan['tiers'][p+str(k)];on|=set(q['show']);on-=set(q['hide'])
 return on
FILES={'cannon':('water-cannon-upgrades/water-cannon-upgrades.blend','02 •'),
       'freezer':('freezer/freezer.blend','Core_Penguin_Yaw'),
       'fan':('giant-fan/giant-fan.blend','GF_Yaw'),
       'lightning':('lightning-tower/lightning-tower.blend','LW_Head')}
def shown(kind,o,a,b):
 if kind=='cannon':return str(o.get('module',o.name.split('_')[0].split(' ')[0])) in cannon.parts(a,b)
 if kind=='freezer':return o.name.split('_')[0] in frost(a,b)
 if kind=='fan':return o.name in breeze(a,b)
 return o.name in wire.visible(a,b)
def known(kind,o):
 """The tower's own nodes, leaving out any stage props saved beside it."""
 n=o.name
 if kind=='cannon':return n.startswith(('01 •','02 •','03 •','RT')) or 'module' in o
 if kind=='freezer':return n.startswith(('Core_','Cap_','Bill_','Gust_','Load_')) or (n[0] in 'BE' and n[1].isdigit())
 if kind=='fan':return n.startswith('GF_')
 return n.startswith(('LW_',)) or (n[0] in 'SO' and n[1].isdigit() and n[2]=='_')
def load(kind,a,b,col):
 """Returns the nodes and the turning head. Hidden parts are removed when nothing hangs from them."""
 path,head=FILES[kind]
 with bpy.data.libraries.load(os.path.join(ART,path)) as (src,dst):dst.objects=src.objects
 objs=[]
 for o in dst.objects:
  if o is None:continue
  if known(kind,o):objs.append(o)
  else:bpy.data.objects.remove(o,do_unlink=True)
 for o in objs:
  col.objects.link(o);o.hide_viewport=False;o.hide_set(False)
  o.hide_render=not(o.type!='MESH' or shown(kind,o,a,b))
 yaw=next(o for o in objs if o.name.startswith(head))
 if kind=='fan' and b>=2:yaw.location.z=fan['yaw_z_tailwind2']
 for o in list(objs):
  if o.hide_render and not o.children:objs.remove(o);bpy.data.objects.remove(o,do_unlink=True)
 return objs,yaw
BUILDS=[(k,6,2) for k in FILES]+[(k,2,6) for k in FILES]
