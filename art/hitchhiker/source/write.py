"""write.py: ../work/ride_<car>.json of all five cars -> ../places.json for the game, with a name for every place and both sides of every conflict.
Then it plays the game: six random weapons in the places that the game gives them, hitchhikers one after the other in their first free place, and counts how many find room."""
import json,os,random,sys
sys.dont_write_bytecode=True;SRC=os.path.dirname(os.path.abspath(__file__));ART=os.path.dirname(os.path.dirname(SRC));sys.path.insert(0,ART+'/car-places/source');from parts import PARTS
def room(car,L,rounds=4000):
 P=json.load(open(ART+'/'+{'hero-buggy':'more-weapons/places.json'}.get(car,car+'/places.json')))['parts'];random.seed(11);n=0;C=[0]*5
 def solve(W,got=()):
  k=len(got)
  if k==len(W):return got
  for i,p in enumerate(P[W[k]]['places']):
   if not any('%s %d'%(W[j],got[j]+1) in p['blocked_by'] for j in range(k)):
    q=solve(W,got+(i,))
    if q is not None:return q
 while n<rounds:
  W=random.sample(list(PARTS),6)
  if any(g in W for x in W for g in P[x]['replaces']):continue
  g=solve(W);n+=1;on={'%s %d'%(a,b+1) for a,b in zip(W,g)};sit=[]
  for p in L:
   if not p.get('optional') and len(sit)<4 and not on&set(p['blocked_by']) and not set(sit)&set(p['not_with']):sit.append(p['number'])
  for k in range(1,len(sit)+1):C[k]+=1
 return {str(k):round(C[k]/n,3) for k in(1,2,3,4)}
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));out={}
for car in('hero-buggy','monster-truck','ice-cream-truck','tow-truck','motorcycle'):
 j=json.load(open(ROOT+'/work/ride_%s.json'%car));L=[]
 # whoever could stand in the way of the road comes last
 order=sorted(range(len(j['places'])),key=lambda i:(j['places'][i]['cam']>.16,i));new={o+1:n+1 for n,o in enumerate(order)};j['places']=[dict(j['places'][o],not_with=sorted(new[m] for m in j['places'][o]['not_with'])) for o in order]
 for i,p in enumerate(j['places']):
  x,y,z=p['at'];side='left' if x>.25 else 'right' if x<-.25 else 'middle';h='low' if z<.8 else 'high' if z>1.6 else ''
  name=('Hangs on behind' if p['clip'][-1]=='B' else 'Sits')+', '+side+(' '+h if h else '')+('' if p['clip'][-1]=='B' else ', back' if y>1 else ', middle' if y>-.4 else ', front')
  L.append(dict(number=i+1,name=name,clip=p['clip'],jump='Hitch_Jump_'+p['clip'][-1],at=[round(q,3) for q in p['at']],turn_z=p['turn_z'],**({'needs':p['needs']} if p['needs'] else {}),**({'optional':True} if p['cam']>.16 else {}),hides_of_the_view=p['cam'],blocked_by=p['blocked_by'],not_with=p['not_with']))
 for p in L:
  for m in p['not_with']:assert p['number'] in L[m-1]['not_with']
 out[car]=dict(size=j['size'],room_beside_six_weapons=room(car,L),places=L);print(car,out[car]['room_beside_six_weapons'],[(p['name'],p['at']) for p in L])
note='Blender axes, car space, metres and degrees about Z, like more-weapons/places.json. at is where the root of the hitchhiker stands, size how big he is drawn on this car (1.1 on the ground). Take the first place that is not blocked: blocked_by lists weapon parts with the number of their place on the same car, not_with other hitchhikers by number. hides_of_the_view: which share of the road ahead he covers from the camera of the game; those marked optional cover more than 0.16. They come last, and the game should leave them out unless hiding the road is fine. needs: these racks from car-places/motorcycle-racks have to be shown while he sits there. If no place is free, he keeps running. room_beside_six_weapons: how often 1, 2, 3 or 4 of them fit beside six random weapons, without the optional places. Made by hitchhiker/source.'
json.dump(dict(note=note,cars=out),open(ROOT+'/places.json','w'),indent=1)
