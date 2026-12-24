"""Write the names on the picture from above and draw the heights below it: python source/label.py work/shots/map.png work/shots/plan.png"""
import sys;sys.path[:0]=['source']
from route import *
from PIL import Image,ImageDraw,ImageFont
im=Image.open(sys.argv[1]).convert('RGB');W,H=im.size;k=W/1800;P=lambda x,y:((float(x)-780)*k+W/2,(95-float(y))*k+H/2)
strip=int(330*k*.8);o=Image.new('RGB',(W,H+strip),'#17314a');o.paste(im);d=ImageDraw.Draw(o);F=lambda s:ImageFont.truetype('../screens/fonts/BowlbyOne-Regular.ttf',int(s*k))
def tag(p,lines,dx,dy,c):
 x,y=P(*line(p)[:2]) if not isinstance(p,tuple) else P(*p);X,Y=x+dx*k,y+dy*k;big,small=F(17),F(11);w=max([d.textlength(lines[0],big)]+[d.textlength(t,small) for t in lines[1:]])+22*k;h=(25+15*len(lines[1:])+7)*k
 d.line([(x,y),(X,Y)],fill='#fff8e6',width=int(3*k));d.ellipse([x-6*k,y-6*k,x+6*k,y+6*k],fill=c,outline='#fff8e6',width=int(2*k));d.rounded_rectangle([X-w/2,Y-h/2,X+w/2,Y+h/2],8*k,fill=c,outline='#fff8e6',width=int(2*k));y=Y-h/2+15*k;d.text((X,y),lines[0],'#fff8e6',big,'mm')
 for t in lines[1:]:y+=17*k;d.text((X,y),t,'#fff8e6',small,'mm')
s=np.arange(0,L,3.);d.line([P(*q) for q in np.c_[line(s)[0],line(s)[1]]],fill='#17314a',width=int(4*k))
for i in (0,1):l=np.arange(0,cutlen(i),3.);x,y,_=short(i,l);d.line([P(*q) for q in zip(x,y)],fill='#0f7f8c',width=int(5*k))
mid=lambda i:tuple(float(v) for v in short(i,cutlen(i)/2)[:2])
coral,teal,navy,purple='#c93d2c','#0f7f8c','#17314a','#6b3f8f'
tag(0.,['START','45 m from the gate of the dam'],70,95,navy);tag(J[0]+9,['JUMP 1','18 m gap, onto the flood'],-20,130,coral);tag(mid(0),['CARPOOL LANE','shortcut, saves 49 m'],-60,-85,teal);tag(J[1]+12,['JUMP 2 • WATERFALL','24 m gap, 21 m down'],-120,-130,coral)
tag(over,['AQUEDUCT','over it, round the drain, and under it'],160,-20,navy);tag(DRAIN[:2],['THE DRAIN'],-190,-50,navy);tag(MOOR,['FIRST FINISH','floats away'],70,190,purple);tag(J[2]+8,['JUMP 3','16 m gap, end of the flood'],50,160,coral);tag(mid(1),['EXPRESS SHIPPING','shortcut, saves 48 m'],60,125,teal);tag(J[3]+9,['JUMP 4','18 m gap, onto the ship'],50,-150,coral);tag(L,['FINISH','on the deck'],60,-120,navy)
for j,b in enumerate(bridges,1):tag(b,['DROP %d'%j],[-20,-45,-60][j-1],[-75,-60,-75][j-1],purple)
# heights along the road
X=lambda a:W*.055+a/L*W*.9;top,bot=H+70*k,H+strip-40*k;Z=lambda z:bot-z/84*(bot-top);a=np.arange(0,L,1.);z=grade(a)
for p,g,m,h,gap in jumps:z=np.where((a>p)&(a<p+gap),np.maximum(grade(p+gap)-9,0),z)
d.text((X(0),H+22*k),'HEIGHT ALONG THE ROAD','#fff8e6',F(14),'lm')
for h in (20,40,60,80):d.line([(X(0),Z(h)),(X(L),Z(h))],fill='#36546d',width=int(1.5*k));d.text((X(0)-8*k,Z(h)),'%d m'%h,'#b9cad6',F(10),'rm')
for a0,a1,c in ((0,FLOOD[0],'#d9a93a'),(FLOOD[0],FLOOD[1],'#5aa9c9'),(FLOOD[1],L-1,'#d9a93a')):q=(a>=a0-1)&(a<=a1);d.polygon([(X(a0),bot)]+list(zip(X(a[q]),Z(z[q])))+[(X(a[q][-1]),bot)],fill=c)
for n,(p,*_) in enumerate(jumps,1):d.text((X(p),Z(float(grade(p)))-13*k),'JUMP %d'%n,'#fff8e6',F(12),'mm')
for v in range(0,2001,500):d.text((X(v),bot+16*k),'%d m'%v,'#b9cad6',F(10),'mm')
d.text((X(over),Z(float(grade(over)))-13*k),'AQUEDUCT','#fff8e6',F(12),'mm');d.text((X(under),bot-12*k),'UNDER IT','#17314a',F(10),'mm');d.text((X(L),bot+16*k),'%d m'%L,'#b9cad6',F(10),'mm')
o.save(sys.argv[2])
