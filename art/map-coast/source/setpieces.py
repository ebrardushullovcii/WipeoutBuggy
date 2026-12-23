"""What stands where on the playground. Used by playground.py in Blender and by the checks.

keep(name, x, y) says whether something from the old layout stays. new() lists what is added:
(mesh, collection, x, y, z, turn, scale, ground normal or None)."""
import random
from math import *
import numpy as np
import playplan as pp
import roundland as R
from roundland import height,at,D,E,pad,grad,H,stunts,gx,gy,fan,moor,lines
GAP=5.2              # least distance between two trunks. The car is 2.5 m wide
def solid_far(u,v,houses=0,kick=0):
 return all(max(abs(u-a),abs(v-b))>6+houses for a,b,_,_ in pp.houses) and all(hypot(u-a,v-b)>pp.KICK_R+kick for a,b in pp.kickers)
def lane(u,v,r):
 """On the run-up, under the flight or on the landing of a big jump?"""
 for _,a,b,dx,dy,l,_h in stunts:
  if -46<(u-a)*dx+(v-b)*dy<l+34 and abs((v-b)*dx-(u-a)*dy)<r:return True
 return (-46<u<52 and abs(v+44)<r) or (-34<v<40 and abs(u+31)<r-1) or (30<v<80 and abs(u+25)<r-1)
def in_town(u,v,m=0):return any(x0-m<u<x1+m and y0-m<v<y1+m for x0,x1,y0,y1 in pp.hollows)
def in_gorge(u,v):return abs(u-1.5)<17 and -56<v<15
def ship_at(u,v,r=20):return any(hypot(u-a,v-b)<r for a,b,_ in moor)
def on_bank(u,v):
 """On the track up to a roof?"""
 for x0,x1,y0,y1,side,z,_far in pp.banks:
  run={'N':v-y1,'S':y0-v,'E':u-x1,'W':x0-u}[side];mid=abs(u-(x0+x1)/2 if side in 'NS' else v-(y0+y1)/2)
  if -2<run<24 and mid<(7.5 if side in 'NS' else 5.5):return True
 return False
def patch(u,v):
 """Ground cover grows in rich patches. The open hills between them stay mostly free."""
 a=sin(u*.061+1.3*sin(v*.043))+sin(v*.067+1.7*sin(u*.037))+.45*sin(u*.19-v*.13);return a>1.02 or coin(v+3,u)<.045
def coin(u,v):return (sin(u*12.9898+v*78.233)*43758.5453)%1
def keep(n,u,v,r=1.):
 if n.startswith(('Boathouse','Net shed','Piles','Coconut','Calamansi','Bridge • capstan','The stitch','Ironwood','Regatta','Reef runner','Salt Rush • departure')):return False
 if n.startswith('Tuff'):return in_gorge(u,v) and r>=1.75 and abs(v+21)>7.5 and not(abs(v+3)<5.2 and u<-6) and not(v<-49 and abs(u-1.5)>9)
 if n.startswith('Wind pump'):return hypot(u-58,v-278)<3
 if n.startswith('Sunbreak Light'):return hypot(u-169,v-38)>3
 if n.startswith(('Heliconia','Wax myrtle')):return (in_gorge(u,v) and not lane(u,v,8)) or (hypot(u-1,v-18)<14)
 if n.startswith(('Course stake','Sail','Bend')):
  if lane(u,v,14) or in_town(u,v,8) or ship_at(u,v) or not solid_far(u,v,2,1) or (u>186 and abs(v-146)<16):return False
  return not n.startswith('Course') or coin(u,v)<.45
 if n.startswith(('Port flag','Drum','Parasol')):return height(u,v)>.05 and solid_far(u,v,2,1) and not ship_at(u,v) and not in_town(u,v) and not lane(u,v,9)
 if n.startswith('Channel float'):return height(u,v)<-.5
 if n.startswith(('Sea oats','Island poppies','Dune carpet','Shingle','Ochre','Pincher')):
  if n[:4]!='Shin' and on_bank(u,v):return False
  if not solid_far(u,v,1.4,.6) or height(u,v)<.06 or at(pad,u,v)<.3 or ship_at(u,v,17):return False
  if n[:4] in('Dune','Sea ','Isla') and not patch(u,v):return False
  if n[:4]=='Shin' and coin(v,u)>.45:return False
  if in_town(u,v,2):return coin(u,v)<.16 and n[:4]!='Dune'
  return u<186 or abs(v-146)>10.5
 return True
# Trees stand in a few groves. (x, y, half width, half depth, trees, kind)
groves=[(-108,-68,11,6,7,'palm'),(-206,108,8,12,8,'palm'),(-88,205,22,16,12,'citrus'),(-4,272,13,7,7,'palm'),(180,250,9,8,7,'palm'),
        (216,92,7,13,7,'palm'),(198,-16,11,6,6,'palm'),(12,37,8,5,3,'palm'),(90,-82,5,5,2,'palm')]
rocks=[(-150,214,3),(224,62,3),(-42,-72,2)]
def open_spot(u,v,r):
 return height(u,v)>.5 and at(D,u,v)>10+r and at(pad,u,v)>6+r and at(E,u,v)>5+r and at(grad,u,v)<.55 and not lane(u,v,13+r) and not in_town(u,v,10) and solid_far(u,v,9,4) and at(fan,u,v)<.01 and not ship_at(u,v,26) and not(abs(u-1.5)<16 and v<14) and not(u>150 and abs(v-146)<24)
def normal(u,v,e=.5):n=np.array([height(u-e,v)-height(u+e,v),height(u,v-e)-height(u,v+e),2*e]);return n/np.linalg.norm(n)
_done=None
def new():
 global _done
 if _done:return _done
 g=random.Random(77);out=[];trunks=[]
 def add(n,c,u,v,z,t=0.,s=1.,up=None):out.append((n,c,u,v,z,t,s,up))
 for u,v,z,k in pp.houses:add('Town house %d'%k,'06',u,v,z,pi/2*(int(u+v)%2))
 for u,v,z in pp.bridges:add('Roof bridge','06',u,v,z)
 for u,v,z,w,*k in pp.wedges:add('Roof wedge %d'%w+''.join(k),'06',u,v,z)
 for u,v,z,a,b in R.kick:n=np.array([-a,-b,1.]);add('Beach-ball kicker','06',u,v,z,g.uniform(0,6.28),1.,tuple(n/np.linalg.norm(n)))
 for a,b,t in moor:
  for n in ('Reef runner • landing ship','Reef runner • sail and pennants'):add(n,'06',a,b,.03,t)
 add('The stitch • causeway','06',0,0,0);add('Salt Rush • departure pier','06',0,0,0);add('Regatta pennants','07',0,0,0)
 def tree(n,u,v,s):
  if any(hypot(u-a,v-b)<GAP for a,b in trunks):return False
  trunks.append((u,v));add(n,'04',u,v,height(u,v)-.17,g.uniform(-pi,pi),s);return True
 for x0,y0,w,d,k,kind in groves:
  got=[]
  if kind=='citrus':
   for i in range(4):
    for j in range(3):
     u,v=x0+(i-1.5)*11+g.uniform(-.6,.6),y0+(j-1)*11+g.uniform(-.6,.6)
     if open_spot(u,v,0) and tree('Calamansi',u,v,g.uniform(1.05,1.3)):got.append((u,v))
  else:
   for _ in range(400):
    if len(got)>=k:break
    r,t=sqrt(g.random()),g.uniform(0,tau);u,v=x0+w*r*cos(t),y0+d*r*sin(t)
    if (open_spot(u,v,0) if kind=='palm' and (x0,y0) not in ((12,37),(90,-82)) else height(u,v)>.5 and at(D,u,v)>9 and at(pad,u,v)>6 and at(E,u,v)>4 and at(grad,u,v)<.6 and not lane(u,v,9)) and tree('Coconut • wind %d'%g.randrange(5),u,v,g.uniform(.85,1.45)):got.append((u,v))
  for u,v in got:                       # bushes hug the trunks, so the lanes between the trees read as lanes
   for _ in range(5):
    t,r=g.uniform(0,tau),g.uniform(.4,1.7);a,b=u+r*cos(t),v+r*sin(t)
    if height(a,b)>.4:add('Heliconia %d'%g.randrange(6) if g.random()<.75 else 'Wax myrtle %d'%g.randrange(4),'05',a,b,height(a,b)-.14,g.uniform(-pi,pi),g.uniform(.7,1.35))
 for label,a,b,dx,dy,l,_h in stunts[:2]:   # two palms on each island, well off the landing
  for s in (-1,1):u,v=a+s*13.5,b+dy*(l+3*s);tree('Coconut • wind %d'%(1+s),u,v,1.05)
 for u,v,k in rocks:
  for j in range(k):
   t=j*2.1+u;a,b=u+2.*cos(t)*(j>0),v+2.*sin(t)*(j>0);r=[3.6,2.3,1.7][j];add('Tuff %02d'%((int(abs(u))+j)%8),'03',a,b,height(a,b)-.42*r,t,(r,r*.9,r*1.15))
 # Sails mark both ends of every lip, outside the part you drive
 marks=[(a,b,dx,dy,11.) for _,a,b,dx,dy,_l,_h in stunts]+[(-9,-44,1,0,10.),(-31,-12,0,1,8.5),(-31,6,0,1,8.5),(-31,24,0,1,8.5),(-25,49,0,1,8.5),(66,191,0,1,12.),(-157,99,1,0,12.),(-101,1,1,0,12.),(170,92,0,1,12.),(-33,200,-1,0,12.)]
 for a,b,dx,dy,w in marks:
  for s in (-1,1):
   u,v=a+w*s*dy,b-w*s*dx
   if height(u,v)>.2 and at(D,u,v)>6.5 and at(pad,u,v)>5:add('Sail 2','07',u,v,height(u,v)-.15,atan2(dy,dx)-s*pi/2)
 _done=out;return out
PLANTS={'Coconut • wind ':'Palm','Heliconia ':'Heliconia','Wax myrtle ':'Myrtle','Island poppies ':'Poppy','Sea oats ':'Oats','Dune carpet ':'Dune'}
def plant(n,k,sandy=False):
 """New mesh for an old plant name, by the table in the plants folder. k spreads the citrus variants."""
 if n.startswith('Calamansi'):return 'Citrus_%02d_LOD0'%(k%3)
 for a,b in PLANTS.items():
  if n.startswith(a):return '%s_%02d_LOD0'%('Agave' if b=='Heliconia' and sandy else b,int(n[len(a):].split('.')[0]))
