"""Write the names on the picture from above and draw the heights below it: python source/label.py work/final/map.png work/final/plan.png"""
import sys;sys.path[:0]=['source']
from route import *
from PIL import Image,ImageDraw,ImageFont
im=Image.open(sys.argv[1]).convert('RGB');W,H=im.size;k=W/2170;P=lambda x,y:((float(x)-965)*k+W/2,(-10-float(y))*k+H/2)
strip=int(330*k);o=Image.new('RGB',(W,H+strip),'#17314a');o.paste(im);d=ImageDraw.Draw(o);F=lambda s:ImageFont.truetype('../screens/fonts/BowlbyOne-Regular.ttf',int(s*k*1.15))
def tag(p,lines,dx,dy,c):
 x,y=P(*line(p)[:2]) if not isinstance(p,tuple) else P(*p);X,Y=x+dx*k,y+dy*k;big,small=F(17),F(11);w=max([d.textlength(lines[0],big)]+[d.textlength(t,small) for t in lines[1:]])+22*k;h=(27+18*len(lines[1:])+7)*k
 d.line([(x,y),(X,Y)],fill='#fff8e6',width=int(3*k));d.ellipse([x-6*k,y-6*k,x+6*k,y+6*k],fill=c,outline='#fff8e6',width=int(2*k));d.rounded_rectangle([X-w/2,Y-h/2,X+w/2,Y+h/2],8*k,fill=c,outline='#fff8e6',width=int(2*k));y=Y-h/2+17*k;d.text((X,y),lines[0],'#fff8e6',big,'mm')
 for t in lines[1:]:y+=19*k;d.text((X,y),t,'#fff8e6',small,'mm')
s=np.arange(0,L,3.);d.line([P(*q) for q in np.c_[line(s)[0],line(s)[1]]],fill='#17314a',width=int(4*k))
for i in (0,1):l=np.arange(0,cutlen(i),3.);x,y,_=short(i,l);d.line([P(*q) for q in zip(x,y)],fill='#0f7f8c',width=int(5*k))
mid=lambda i:tuple(float(v) for v in short(i,cutlen(i)/2)[:2]);saves=lambda i:cuts[i][1]-cuts[i][0]-cutlen(i)
coral,teal,navy,purple='#c93d2c','#0f7f8c','#17314a','#6b3f8f';turn=[b for b in belts if b[0].startswith('Carousel')][0];wrong=[b for b in belts if b[0].startswith('Wrong')][0]
tag(0.,['START','check-in'],-35,-95,navy);tag(mid(0),['DUTY FREE','shortcut, saves %.0f m'%saves(0)],0,-100,teal);tag(J[0]+9,['JUMP 1','%.0f m gap'%jumps[0][4]],-35,-120,coral);tag(at(8)+42,['BAGGAGE SORTER','right, left, right, left'],110,-140,navy);tag(J[1]+12,['JUMP 2 • OVERSIZE BAGGAGE','%.0f m gap, 18 m down'%jumps[1][4]],-185,60,coral)
tag((turn[1]+turn[2])/2,['CAROUSEL','half circle, two belts'],80,95,navy);tag((wrong[1]+wrong[2])/2,['WRONG WAY','belt against you'],-10,-105,navy);tag(mid(1),['JET BRIDGE','shortcut, saves %.0f m'%saves(1)],20,95,teal);tag(J[2]+8,['JUMP 3','%.0f m over a plane'%jumps[2][4]],55,-120,coral);tag(J[3]+13,['LAST JUMP','%.0f m gap, 20 m down'%jumps[3][4]],20,-130,coral)
tag(CALL,['THE CALL','the plane starts to roll'],-60,125,navy);tag(PLANE,['PLANE WAITS HERE'],80,-130,navy);tag(L,['LAST LINE','too late'],-20,-125,navy)
for j,b in enumerate(bridges,1):tag(b,['DROP %d'%j],[15,-70,20][j-1],[75,-30,75][j-1],purple)
# heights along the road
X=lambda a:W*.055+a/L*W*.9;top,bot=H+80*k,H+strip-45*k;lo,hi=float(grade(np.arange(0,L)).min())-12,float(grade(np.arange(0,L)).max())+3;Z=lambda z:bot-(z-lo)/(hi-lo)*(bot-top);a=np.arange(0,L,1.);z=grade(a)
for p,g,m,h,gap in jumps:z=np.where((a>p)&(a<p+gap),grade(p+gap)-9,z)
d.text((X(0),H+22*k),'HEIGHT ALONG THE ROAD','#fff8e6',F(14),'lm')
for h in range(int(-(-lo//20)*20),int(hi)+1,20):d.line([(X(0),Z(h)),(X(L),Z(h))],fill='#36546d',width=int(1.5*k));d.text((X(0)-8*k,Z(h)),'%d m'%h,'#b9cad6',F(10),'rm')
for a0,a1,c in ((0,CALL,'#e8834a'),(CALL,L-1,'#d9a93a')):q=(a>=a0-1)&(a<=a1);d.polygon([(X(a[q][0]),bot)]+list(zip(X(a[q]),Z(z[q])))+[(X(a[q][-1]),bot)],fill=c)
for n,(p,*_) in enumerate(jumps,1):d.text((X(p),Z(float(grade(p)))-15*k),'JUMP %d'%n,'#fff8e6',F(12),'mm')
d.text((X((CALL+L)/2),bot-14*k),'THE PLANE ROLLS','#17314a',F(11),'mm')
for v in range(0,2001,500):d.text((X(v),bot+18*k),'%d m'%v,'#b9cad6',F(10),'mm')
d.text((X(L),bot+18*k),'%d m'%round(L),'#b9cad6',F(10),'mm')
o.save(sys.argv[2])
