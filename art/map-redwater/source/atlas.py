"""Add a key to the untouched orthographic render, and make a driver contact sheet."""
from PIL import Image,ImageDraw,ImageFont
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));import lettering
import numpy as np
from pathlib import Path
import os,json
root=Path('renders')
plan=json.loads(Path('work/map.json').read_text(encoding='utf8'));PX=1722/760
ink='#15283b';cream='#ffefd4';gold='#ffc33e';mint='#41edd5';orange='#ff7842';pink='#bc2f23'
def face(n):return lettering.face('Barlow',n)
scene=Image.open(os.getenv('PLATE','work/plan.png')).convert('RGB')
W,H=scene.size
assert (W,H)==(1722,1290)
out=Image.new('RGB',(W,H+206),ink);out.paste(scene,(0,104))
S=2
overlay=Image.new('RGBA',(W*S,(H+206)*S))
p=ImageDraw.Draw(overlay)
def pt(a):return tuple(round(float(x)*S) for x in a)
def dot(a,r,c,stroke=ink,b=3):
 p.ellipse([pt(a-r),pt(a+r)],fill=c,outline=stroke,width=S*b)
def line(a,b,c,w):p.line([pt(a),pt(b)],fill=c,width=S*w)
def lab(a,string,n,c=cream,anchor='mm'):
 p.text(pt(a),string,font=face(n*S),fill=c,anchor=anchor)
def xy(q):return np.array([861+q[0]*PX,104+645-(q[1]-12)*PX])
def tag(q,name,shift,c=cream,n=22):
 a=xy(q);b=a+shift
 length=(face(n*S).getlength(name)/S+26)/2
 line(a,b,ink,4);dot(a,5,c,ink,2)
 p.rounded_rectangle([pt(b-[length,20]),pt(b+[length,20])],radius=9*S,fill=ink)
 lab(b,name,n,c)
def arrow(a,b,sz=11,c=cream):
 u=(b-a)/np.linalg.norm(b-a);v=np.array([-u[1],u[0]])
 for k,col in [(1.4,ink),(.89,c)]:
  p.polygon([pt(a+sz*k*(u*i+v*j)) for i,j in [(1.5,0),(-1,-1),(-.52,0),(-1,1)]],fill=col)
def diamond(a):
 p.polygon([pt(a+b) for b in [[0,-14],[12,0],[0,14],[-12,0]]],fill=gold,outline=ink,width=3*S)
lab((34,51),'REDWATER',51,cream,'lm')
lab((378,54),'DUNES, MESAS AND A MINING TOWN',23,orange,'lm')
lab((1682,54),'35 SQUARES     •     10 GROUPS     •     12 PICKUPS',22,cream,'rm')
for j,q in enumerate(plan['roads']):
 for i in range(25,len(q)-15,13):dot(xy(q[i]),2.4,ink,ink,1)
 for i in range(66,len(q)-35,115):arrow(xy(q[i]),xy(q[i+6]))
 tag(q[0],str(j+1)+'   '+plan['names'][j].upper(),[(36,98),(-44,72),(-40,-92),(40,-66)][j],cream,23)
 dot(xy(q[0]),20,ink,cream,3);lab(xy(q[0]),str(j+1),22)
for i in range(23,len(plan['river']),93):
 r=plan['river'];arrow(xy(r[i]),xy(r[(i+4)%len(r)]),8,orange)
for j,(x,y,theta) in enumerate(plan['resets']):
 if j not in (27,):dot(xy((x,y)),4,cream,ink,2)
for tag0,q,delta in [('MINE',(-165,67),(-150,30)),('TOWN',(-18,-119),(150,100)),('RACETRACK',(40,-176),(-20,72)),('NEXT RACE',plan['gate'],(70,52)),('TANK',(0,0),(-150,30)),('CANNON',plan['cannon'],(-104,62)),('ARCH',(-7,156),(96,-60)),('LONG JUMP',(-43,-203),(-150,-16)),('MESA',(92,-205),(150,-30)),('DUNE SEA',(-300,-60),(0,0)),('DUNE SEA',(300,-150),(0,0)),('KICKER',(53,-12),(120,-14))]:
 tag(q,tag0,delta,gold if tag0 in ['CANNON','LONG JUMP'] else cream,20)
a,b=xy(plan['cannon']),xy(plan['catch'])
for t in np.arange(0,1,.021):line(a+(b-a)*t,a+(b-a)*(t+.012),ink,7);line(a+(b-a)*t,a+(b-a)*(t+.012),mint,4)
arrow(b-[47,0],b,14,mint)
for n,x,y,z in plan['loot']:diamond(xy((x,y)))
for _,x,y,t,g in plan['sites']:
 a=xy((x,y))
 c=mint if g else gold
 p.polygon([pt(a+np.array([np.cos(t+w),-np.sin(t+w)])*11.5) for w in (np.arange(4)+.5)*np.pi/2],fill=c,outline=ink,width=2*S)
lab((1653,148),'N',22,ink)
arrow(np.array([1653,189]),np.array([1653,182]),15)
y=H+154
for x,color,word in [(45,gold,'Single'),(213,mint,'Linked'),(390,gold,'Loot'),(565,cream,'Recovery'),(805,cream,'Road'),(980,orange,'Wash'),(1170,mint,'Cannon')]:
 a=np.array([x,y])
 if x in (45,213):p.rectangle([pt(a-10),pt(a+10)],fill=color)
 elif x==390:diamond(a)
 elif x==565:dot(a,7,cream,cream)
 else:arrow(a,a+[1,0],12,color)
 lab(a+[28,0],word,22,cream,'lm')
line(np.array([1590-50*PX,y]),np.array([1590,y]),cream,5)
for x in (1590-50*PX,1590):line(np.array([x,y-8]),np.array([x,y+8]),cream,3)
lab((1611,y),'50 m',22,cream,'lm')
out.paste(overlay.resize(out.size,Image.Resampling.LANCZOS),(0,0),overlay.getchannel('A').resize(out.size,Image.Resampling.LANCZOS))
out.save(root/'plan.png')
names=['Garage','Dune sea','Onto the roofs','Main street','Racetrack','Over or under','Mine','From the mesa','Surf the dunes','Cannon']
files=sorted(root.glob('[0-9][0-9]-*.png'));w,h=960,540;sheet=Image.new('RGB',(2*w+24,5*(h+52)+8),ink);d=ImageDraw.Draw(sheet)
for j,(file,n) in enumerate(zip(files,names)):
 x=8+j%2*(w+8);y=j//2*(h+52);d.text((x+10,y+27),n.upper(),font=face(24),fill=cream,anchor='lm');sheet.paste(Image.open(file).convert('RGB').resize((w,h),Image.Resampling.LANCZOS),(x,y+50))
sheet.save(root/'driver.jpg',quality=92)
