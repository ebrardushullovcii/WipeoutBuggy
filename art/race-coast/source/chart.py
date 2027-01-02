"""Route key over the orthographic plate. Use after rendering overview."""
from PIL import Image,ImageDraw,ImageFont
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
from pathlib import Path
import os
from route import *
source=Path('renders/overview.png')
dest=Path(os.getenv('CHART',str(source)))
im=Image.open(source).convert('RGBA')
assert im.size==(1600,1000)
S=3
layer=Image.new('RGBA',(1600*S,1000*S))
pen=ImageDraw.Draw(layer)
ink='#0c3045';cream='#fff6d8';orange='#ff5325';mint='#18e3ce';gold='#ffbc1e'
def pt(q):return tuple(round(float(v)*S) for v in q)
def dot(q,r,color,edge=None,w=1):
 x,y=q;pen.ellipse([pt((x-r,y-r)),pt((x+r,y+r))],color,edge,w*S)
def line2(p,q,c,w):pen.line((pt(p),pt(q)),fill=c,width=w*S)
def poly(pts,c):pen.polygon([pt(p) for p in pts],c)
def label(q,txt,size,color,stroke=0,edge=ink,anchor='mm'):
 pen.text(pt(q),txt,font=face('Archivo Black',size*S),anchor=anchor,fill=color,stroke_width=stroke*S,stroke_fill=edge)
def box(x,y,w,h,r,c):pen.rounded_rectangle([pt((x,y)),pt((x+w,y+h))],r*S,c)
def project(p):
 a=np.array([61,-386,1240],float);a/=np.linalg.norm(a)
 u=np.array([386,61,0],float);u/=np.linalg.norm(u)
 v=np.cross(a,u)
 q=np.array(p)-[568,84,0]
 return np.array([800,500])+1600/1340*np.array([q@u,-q@v])
def pos(d):return project(cross(d))
def pointer(p,q,size=1):
 d=(q-p)/np.linalg.norm(q-p);w=np.array([-d[1],d[0]])
 for r,c in [(1.25,ink),(.86,cream)]:
  poly([p+size*r*(d*x+w*y) for x,y in [(9,0),(-6,7),(-3,0),(-6,-7)]],c)
def sign(p,text,offset,color,wide):
 x,y=p;u,v=x+offset[0],y+offset[1]
 line2(p,(u,v),ink,5);line2(p,(u,v),cream,2)
 dot(p,6,color,ink,2)
 box(u-wide/2-2,v-17,wide+4,34,10,ink);box(u-wide/2,v-15,wide,30,8,color)
 label((u,v-1),text,15,ink)
def hazard(p):
 u,v=p
 for r,c in [(16,ink),(13,orange)]:poly([(u-r,v),(u,v-r),(u+r,v),(u,v+r)],c)
 label((u,v-2),'!',18,cream)
def leap(p):
 dot(p,14,ink);dot(p,11,mint)
 x,y=p
 for dy in [-3,2]:poly([(x+a,y+b+dy) for a,b in [(-6,0),(0,-4),(6,0),(6,3),(0,-1),(-6,3)]],ink)
for d in np.arange(0,L,8):
 dot(pos(d),2.21,ink);dot(pos(d),1.51,cream)
for d in [56,160,266,339,449,565,736,891,977,1102,1176,1266,1375,1566,1772,1860]:pointer(pos(d),pos(d+1))
for i in [0,1]:
 for l in np.arange(10,cutlen(i)-6,7):
  p=project(short(i,l));dot(p,3.11,ink);dot(p,2.23,gold)
for d in [657,818,1470]:hazard(pos(d))
for d,*_ in jumps:leap(pos(d))
sign(pos(1),'START',(7,-67),cream,83)
sign(pos(L),'FINISH',(-18,-69),cream,88)
sign(project(short(0,94)),'NEEDLE PIER',(21,-59),gold,144)
sign(project(short(1,94)),'FLUME NINE',(-24,-68),gold,135)
# Lettering and legend stay outside the racing surface.
label((57,92),'SALT RUSH',66,ink,7,ink,'lm')
label((57,86),'SALT RUSH',66,cream,5,ink,'lm')
box(54,139,373,37,10,ink)
label((67,156),'SUNBREAK  /  REDWATER     1.94 KM',16,cream,anchor='lm')
box(50,889,624,66,20,ink)
for i,(txt,x0) in enumerate([('ROUTE',79),('CUT',227),('JUMP',349),('DROP SPAN',481)]):
 if i==0:pointer(np.array([x0,922]),np.array([x0+1,922]),1.28)
 if i==1:
  for dx in [-9,0,9]:dot((x0+dx,922),3.1,gold)
 if i==2:leap((x0,922))
 if i==3:hazard((x0,922))
 label((x0+24,921),txt,16,cream,anchor='lm')
Image.alpha_composite(im,layer.resize(im.size,Image.Resampling.LANCZOS)).convert('RGB').save(dest)
