import bpy,os,sys,json
sys.path.insert(0,os.path.abspath('source'))
from roundland import *
s=bpy.context.scene
obs=[];trees=[]
for o in [ob for col in s.collection.children if col.name[:2] in ('03','04','06','07') for ob in col.objects]:
 a,v,h=o.location
 for n,r in [('Tuff',1.05),('Coconut',.83),('Sunbreak Light',5),('Wind pump',3.25),('Calamansi',.72),('Link • bollard',.42)]:
  if o.name.startswith(n):
   obs.append([a,v,r*max(o.scale.xy),o.name])
   if n in ['Coconut','Calamansi','Sunbreak Light','Wind pump','Tuff']:
    trees.append([a,v,max(0,max((o.matrix_world@p.co).z for p in o.data.vertices)-height(a,v)),r*max(o.scale.xy),n])
   break
for a in [-7.5,10.5]:
 for v in [-26.59,-17.41]:pass
import playplan as pp
for a in [-7.5,10.5]:
 for v in [sum(pp.DECK)/2-5.1,sum(pp.DECK)/2+5.1]:obs.append([a,v,.55,'Piling'])
json.dump(dict(obs=obs,trees=trees,recovery=[list(o.location) for o in s.objects if o.name.startswith('Recovery_')]),open('work/solids.json','w'))
for i,q in enumerate(lines,1):
 pts=bpy.data.objects['SurferPath_%02d'%i].data.splines[0].points
 assert np.allclose(np.array([p.co[:3] for p in pts]),q)
for _,a,v,h in plots:
 assert max(abs(height(a+i,v+j)-h) for i in range(-4,5) for j in range(-4,5))<.001
for g,h in foundations:
 assert np.ptp(H[g.outside(x,y)<=1.5])<.001 and abs(height(g.x,g.y)-h)<.001,g.name
for j,(r,a,v,h,turn,i) in enumerate(sites,1):
 o=bpy.data.objects['TowerSquare_%02d'%j];p=o.matrix_world.translation
 assert hypot(p.x-a,p.y-v)<.001 and o['route']==r and o['group']==i and abs(p.z-h-.11)<.06
 if i:assert '%02d'%j in bpy.data.objects['TowerGroup_%02d'%i]['squares'].split(',')
for o in list(s.objects):
 if o.name.startswith('HT_') and not o.parent:print(o.name,tuple(o.location))
for prefix in ['TowerSquare_','TowerGroup_','GroupOutline_','Loot_','Recovery_','Spawn_','SurferPath_']:print(prefix,len([o for o in s.objects if o.name.startswith(prefix)]))
