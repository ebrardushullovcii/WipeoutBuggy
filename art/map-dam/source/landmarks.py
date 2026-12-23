"""The landmarks from pieces/. Run on its own, it writes their solid shapes to work/landmarks.json, so land.py, parts.py and the test car know them:
blender -b --factory-startup --python-exit-code 1 -P source/landmarks.py
look.py uses place() to put them on the map."""
import bpy,json,re,sys
from math import radians
from pathlib import Path
def bring(folder):
 with bpy.data.libraries.load(str(Path('pieces',folder,folder+'.blend').resolve())) as (a,b):b.objects=[n for n in a.objects if '_LOD' not in n]
 return [o for o in b.objects if o and o.type=='MESH']
def place(plan,collection):
 """Every piece on its spot, with the map's own materials. Solid shapes stop the car, but no camera sees them."""
 out=[]
 for folder,x,y,z,turn in plan['landmarks']:
  for o in bring(folder):
   collection.objects.link(o);o.location=(x,y,plan['levels'][0] if o.name.endswith('Duck') else z);o.rotation_euler=(0,0,radians(turn));solid=o.name.endswith(' Solid');o['solid']=int(solid)
   for s in o.material_slots:
    m=bpy.data.materials.get(re.sub(r'\.\d+$','',s.material.name))
    if m:s.material=m
   o.hide_render=o.hide_viewport=False                                 # the pieces' files hide the solid shape, and the export skips hidden things
   if solid:
    o.display_type='WIRE'
    for k in ('camera','diffuse','glossy','transmission','volume_scatter','shadow'):setattr(o,'visible_'+k,False)
   out.append(o)
 return out
if __name__=='__main__' and Path(sys.argv[sys.argv.index('-P')+1]).name=='landmarks.py':
 out={}
 for folder in ('boat-house','fish-ladder','gift-shop','dam-horn','lake-gauge'):
  o=next(o for o in bring(folder) if o.name.endswith(' Solid'));out[folder]=dict(name=o.name,v=[[round(c,4) for c in v.co] for v in o.data.vertices],f=[list(p.vertices) for p in o.data.polygons])
 Path('work/landmarks.json').write_text(json.dumps(out));print('LANDMARKS',{k:(d['name'],len(d['f'])) for k,d in out.items()})
