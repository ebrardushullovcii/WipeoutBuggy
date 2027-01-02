"""Graphic key over Blender's orthographic camera plate."""
import numpy as np, json,os
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
from PIL import Image,ImageFont,ImageDraw
from pathlib import Path
layout=json.load(open('work/layout.json',encoding='utf8'))
src=Path(os.getenv('PLATE','work/plan.png'))
im=Image.open(src).convert('RGBA');assert im.size==(1600,1000)
K=3
layer=Image.new('RGBA',(1600*K,1000*K))
p=ImageDraw.Draw(layer)
ink='#102f41';milk='#fff7dc';mint='#35eac3';gold='#ffbd21'
colors=['#ff5838','#30d8ff','#ffe153','#c68cff']
def pos(u,v,*args):return np.array([800+1600*u/684,500-(v-100)*1600/684])
def pt(q):return tuple(round(float(n)*K) for n in q)
def line(q,c,w):p.line([pt(t) for t in q],c,round(w*K),joint='curve')
def dot(q,r,c,ed=None,w=1):
 a,b=q;p.ellipse([pt((a-r,b-r)),pt((a+r,b+r))],c,ed,round(w*K))
def box(x,y,w,h,r,c,edge=None,d=1):
 p.rounded_rectangle([pt((x,y)),pt((x+w,y+h))],r*K,c,edge,round(d*K))
def text(q,label,sz,c=milk,anchor='lm',stroke=0):
 f=face('Archivo Black',sz*K)
 p.text(pt(q),label,font=f,anchor=anchor,fill=c,stroke_width=round(stroke*K),stroke_fill=ink)
def poly(q,c):p.polygon([pt(t) for t in q],c)
def arrow(m,v,size=1):
 v=v/np.linalg.norm(v);u=np.array([-v[1],v[0]])
 for r,c in [(1.29,ink),(.83,milk)]:
  poly([m+size*r*(a*v+b*u) for a,b in [(10,0),(-6,8),(-3,0),(-6,-8)]],c)
def plot(q):
 x,y=q
 box(x-10,y-10,20,20,3,ink)
 box(x-7.5,y-7.5,15,15,2,mint)
 for a,b in ((4.7,0),(0,4.7)):line([(x-a,y-b),(x+a,y+b)],ink,2.7)
def turned(q,r,c,ang,size=1.):
 """A tower square at map scale, turned the way it is built."""
 u=np.array([np.cos(ang),-np.sin(ang)]);v=np.array([u[1],-u[0]])
 for k,col in ((size*10,ink),(size*7.6,c)):poly([q+k*(i*u+j*v) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],col)
 for e in (u,v):line([q-e*4.7*size,q+e*4.7*size],ink,2.7)
def swell(q,r):
 """Rounded outline r pixels outside a convex polygon."""
 q=[np.array(e) for e in q]
 for c,k in ((ink,r+6),(milk,r+3.4),('#e0704a',r)):
  poly(q,c);line(q+q[:2],c,2*k)
  for e in q:dot(e,k,c)
def cluster(hub,squares,outline):
 swell(outline,3)
 for s0,_ in squares:line([hub,s0],ink,9)
 for s0,_ in squares:line([hub,s0],gold,4.6)
 for s0,ang in squares:turned(s0,0,mint,ang)
 dot(hub,6.5,ink);dot(hub,3.9,gold)
def loot(q):
 x,y=q
 for r,c in [(13,ink),(9.5,gold),(5.5,milk)]:poly([(x+r,y),(x,y+r),(x-r,y),(x,y-r)],c)
def plate(q,txt,w,col=milk):
 u,v=q;box(u-w/2,v-17,w,34,9,ink);text((u,v-1),txt,16,col,'mm')
for i,route in enumerate(layout['lines']):
 points=np.array([pos(*t) for t in route]);col=colors[i]
 line(points,ink,10);line(points,col,5.8)
 for j in range(69,len(points)-23,98):arrow(points[j],points[j+1]-points[j-1])
 x,y=points[0];dot((x,y),18,ink);dot((x,y),14,col);text((x,y-1),str(i+1),20,ink,'mm')
for g in layout['groups']:
 cluster(pos(g['x'],g['y']),[(pos(*layout['sites'][j-1][1:3]),layout['sites'][j-1][4]) for j in g['squares']],[pos(*e) for e in g['outline']])
alone=[s0 for s0 in layout['sites'] if not s0[5]]
for s0 in alone:plot(pos(s0[1],s0[2]))
for label,a,b,h in layout['loot']:loot(pos(a,b))
for color,w in [(ink,8),(milk,4)]:
 for v in range(52,156,8):line([pos(32,v),pos(32,v+5)],color,w)
for v in (62,142):arrow(pos(32,v),np.array([0,-1]),1.18)
dot(pos(32,104),24,ink);dot(pos(32,104),20,'#0caabc',milk,2)
q=pos(32,104)
dot(q+[0,3],10,milk);poly([q+e for e in [(-9,0),(0,-14),(9,0)]],milk)
dot(q+[3,4],3,'#0caabc')
x,y=pos(*layout['gate'])
for i in range(4):
 for j in range(3):box(x+(i-2)*9,y+(j-1.5)*9,9.2,9.2,0,milk if (i+j)%2 else ink)
plate((x+75,y-42),'SALT RUSH',133,gold)
# Edge labels leave paths and the tower sites visible.
for i,(txt,u,v,w) in enumerate([('SHIPWRECK',284,908,158),('BEACON',1451,748,119),('ORCHARD',169,301,138),('HIGH TIDE',1170,66,140)]):
 plate((u,v),str(i+1)+'  '+txt,w,colors[i])
text((48,71),'SUNBREAK',48,ink,stroke=6);text((48,67),'SUNBREAK',48,milk,stroke=4)
text((48,120),'CAY',48,ink,stroke=6);text((48,116),'CAY',48,gold,stroke=4)
box(43,159,236,36,9,ink);text((57,176),'DEFEND HIGH TIDE',17)
sizes=[len(g['squares']) for g in layout['groups']]
box(1160,790,400,172,15,ink)
def key(x0,y0,n,label):
 r0=9*684/1600*0+21/np.sin(np.pi/n);r0=21 if n==2 else r0/2*1.05
 c0=np.array([x0,y0]);a0=0 if n==2 else -np.pi/2 if n==3 else np.pi/4
 sq=[(c0+r0*.62*np.array([np.cos(a0+2*np.pi*k/n),np.sin(a0+2*np.pi*k/n)]),-(a0+2*np.pi*k/n)) for k in range(n)]
 for s0,_ in sq:line([c0,s0],gold,3.4)
 for s0,ang in sq:turned(s0,0,mint,ang,.62)
 dot(c0,3.6,gold);text((x0+31,y0-1),label,15)
plot((1194,822));text((1225,821),'%d SINGLE SQUARES'%len(alone),15)
key(1194,862,2,'%d LINKED PAIRS'%sizes.count(2))
key(1194,903,3,'%d GROUPS OF 3'%sizes.count(3))
key(1194,941,4,'%d GROUP OF 4'%sizes.count(4))
loot((1438,822));text((1459,821),'12 CACHES',13)
line([(1429,862),(1447,862)],milk,3);arrow(np.array([1438,862]),np.array([1,0]),.91);text((1459,861),'GARAGE',13)
dot((1438,903),10,'#0caabc',milk,2);text((1459,902),'TANK',13)
text((1429,941),'%d IN ALL'%sum(sizes+[len(alone)]),13,mint)
box(1410,38,150,51,11,ink)
text((1431,62),'N',17,milk,'mm');arrow(np.array([1450,63]),np.array([0,-1]),.92)
line([(1475,71),(1534,71)],milk,2)
for x in [1475,1534]:line([(x,67),(x,75)],milk,2)
text((1505,54),'25 m',13,milk,'mm')
Image.alpha_composite(im,layer.resize(im.size,Image.Resampling.LANCZOS)).convert('RGB').save(os.getenv('KEYED','renders/plan.png'))
