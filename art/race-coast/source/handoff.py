"""Compare the actual saved scenes. Preserve old object identities at the Unreal boundary."""
import csv, json
from pathlib import Path
import numpy as np
from route import jumps, short, cutlen, shortcut_width
from scipy.ndimage import map_coordinates
a,b=[json.loads(Path('work/'+name+'.json').read_text()) for name in ['before','after']]
assert a['collections']==b['collections'] and a['spans']==b['spans']
old,new=a['markers'],b['markers']
assert old.keys()==new.keys() and len(new)==353
with open('marker-changes.csv','w',encoding='utf8',newline='') as stream:
 out=csv.writer(stream,lineterminator='\n')
 out.writerow(['name','old_x','old_y','old_z','new_x','new_y','new_z','old_clear_half_width','new_clear_half_width'])
 for name,(xyz,rot,props) in new.items():
  prev,angles,fields=old[name]
  assert angles==rot
  assert {k:v for k,v in props.items() if k!='clear_half_width'}=={k:v for k,v in fields.items() if k!='clear_half_width'}
  if name.startswith(('Grid ','Item ','CP ','Release ','Pivot ','Line ','Reset ')):assert prev[:2]==xyz[:2]          # the crests only lift markers
  if prev!=xyz or props!=fields:
   out.writerow([name,*[round(v,5) for v in prev+xyz],fields.get('clear_half_width',''),props.get('clear_half_width','')])
print('Markers moved',sum(old[k][0]!=new[k][0] for k in old))
print('Gate changes',sum(old[k][2]!=new[k][2] for k in old))
# Explicit local trigger extents. Use route ownership at forks and ignore upright
# vehicles on the live surface. Fallen cars should reappear travelling forward.
rescue=[]
for i,(p,g,m,h,gap) in enumerate(jumps):
 for side in [-1,1]:
  tag='Jump %d • catch volume %d'%(i+1,side)
  rescue.append(dict(marker=tag,target=new[tag][2]['target'],right_m=[-42,0] if side==-1 else [0,42],
                     from_lip_m=[-1,gap+2],below_world_z_m=new['Jump %d • catch'%(i+1)][0][2]-1.3))
ground=np.load("work/land.npz")["z"]
for i,name in enumerate(['Needle Pier','Flume Nine']):
 stations=[56,70.5,93,115.5,130]
 extent=36 if i==0 else 24
 limits=[extent]+[(l+r)/2 for l,r in zip(stations,stations[1:])]+[cutlen(i)-extent]
 # Every high edge in the first two metres beyond either boardwalk must be
 # inside a recovery band, including the approaches of the arched red deck.
 station=np.linspace(0,cutlen(i),2001)
 for sign in [-1,1]:
  for offset in np.arange(0,2.01,.25):
   x,y,deck=short(i,station,sign*(shortcut_width(i,station)+offset))
   floor=map_coordinates(ground,[(y+270)/1.5,(x+174)/1.5],order=1)
   drops=station[deck-floor>.65]
   assert np.all((drops>=limits[0])&(drops<=limits[-1]))

 for k in range(5):
  for side in [-1,1]:
   tag=name+' • catch %d.%d'%(k,side)
   rescue.append(dict(marker=tag,target=new[tag][2]['target'],side=side,
                      from_fork_m=limits[k:k+2],outside_deck_m=[0,13],below_deck_m=.65))
assert len(rescue)==26 and len({r['marker'] for r in rescue})==26
for r in rescue:assert r['target'] in new
Path('recovery.json').write_text(json.dumps(rescue,indent=2,ensure_ascii=False)+'\n')
