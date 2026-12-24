# One picture of every icon we made, old and new, at 300 px and at the 58 px of the driving screen, in colour and gray. python overview.py -> ../overview.jpg
import os
from PIL import Image,ImageDraw,ImageFont
A=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));F=lambda s,f='BowlbyOne-Regular':ImageFont.truetype(f'{A}/screens/fonts/{f}.ttf',s)
def committed(folder):
 # icons of the other folders count only once they are committed, and exactly as committed: {name: picture}
 import subprocess,io
 g=lambda *a:subprocess.run(['git','-C',A,*a],capture_output=True,check=True).stdout
 return {os.path.basename(f)[:-4]:Image.open(io.BytesIO(g('show','HEAD:./'+f))) for f in g('ls-tree','--name-only','HEAD',folder+'/').decode().split() if f.endswith('.png')}
COM={d:committed(d) for d in('weapons-and-items/icons','more-weapons/icons','super-weapons/icons','whale-drop/icons','finds/icons')}
G=[('Effects',(12,135,132),'icons','longer-lasting bounce critical-hits lucky magnet big-tank armor chain-reaction last-stand wet-socks grudge show-off snacks cactus-hug'),('Effects',(12,135,132),'weapons-and-items/icons','more-at-once bigger-area faster-firing speed-is-power air-time giant-mode'),
('Enemies and bosses',(29,51,73),'icons','kite-surfer car-hunter crowd-carrier small-surfer surf-van board-giant kite-captain shark-rider surfer-king planet-gouda lord-thermidor cuckoo-klaus big-brenda excess-baggage surfer tower-breaker'),('Garage and vehicles',(29,51,73),'icons','part-engine part-suspension part-tires part-armor repair motorcycle monster-truck tow-truck ice-cream-truck'),('Shrines and secrets',(29,51,73),'finds/icons','golden-duck wheel-of-misfortune king-of-the-sandcastle leap-of-shame car-shopping-cart shopping-cart-wheel tower-gnorman'),('Drivers, and their faces at 30 health or less',(29,51,73),'icons','nana-nitro nana-nitro-worried captain-crumbs captain-crumbs-worried big-tuna big-tuna-worried dj-coconut dj-coconut-worried pinchy pinchy-worried professor-puddle professor-puddle-worried tina-torque tina-torque-worried lucky-lou lucky-lou-worried sir-floats sir-floats-worried kevin-the-intern kevin-the-intern-worried'),('Drivers below 150 px, only the face',(29,51,73),'icons','professor-puddle-small professor-puddle-small-worried tina-torque-small tina-torque-small-worried lucky-lou-small lucky-lou-small-worried sir-floats-small sir-floats-small-worried kevin-the-intern-small kevin-the-intern-small-worried'),
('Weapons',(242,74,34),'weapons-and-items/icons','personal-wave shark-pack beach-ball coconut-mortar rubber-duck-army boomerang-surfboard'),('Weapons',(242,74,34),'more-weapons/icons',' '.join(sorted(COM['more-weapons/icons']))),('Weapons',(242,74,34),'whale-drop/icons','whale-drop'),('Super weapons',(242,74,34),'super-weapons/icons',' '.join(sorted(COM['super-weapons/icons']))),('Race items',(224,138,44),'weapons-and-items/icons','water-balloon banana-board mini-wave seagull-thief')]
NEW='icons';C=[]
for t,c,d,l in G:
 for n in l.split():C.append((t,c,d==NEW,n,(COM[d][n] if d in COM else Image.open(f'{A}/{d}/{n}.png')).convert('RGBA')))
R=[];[(R.append([]) if not R or R[-1][0][0]!=x[0] or len(R[-1])==(8 if x[0].startswith('Drivers') else 9) else None,R[-1].append(x)) for x in C]
cw,ch,m=330,452,30;H=110;last=None;rows=[]
for r in R:
 if r[0][0]!=last:H+=64;last=r[0][0]
 rows.append(H);H+=ch
S=Image.new('RGB',(cw*9+2*m,H+20),(14,27,40));d=ImageDraw.Draw(S);d.text((m+6,28),'Wipeout Buggy icons',(251,240,208),font=F(54));d.text((S.width-m,62),'300 px, then 58 px in colour and gray. Mustard name = made in this folder',(253,185,42),font=F(32,'BarlowSemiCondensed-Bold'),anchor='rm');last=None
for r,y in zip(R,rows):
 if r[0][0]!=last:last=r[0][0];d.text((m+6,y-50),last,(251,240,208),font=F(34))
 for i,(t,c,new,n,im) in enumerate(r):
  x=m+i*cw;d.rounded_rectangle((x+5,y,x+cw-5,y+ch-12),20,c,(251,240,208),3);b=im.resize((300,300),Image.LANCZOS);S.paste(b,(x+15,y+6),b);d.rounded_rectangle((x+14,y+346,x+cw-14,y+ch-22),12,(29,51,73))
  d.text((x+cw/2,y+326),{'big-tuna':'Big Tuna','dj-coconut':'DJ Coconut','nana-nitro':'Nana Nitro','captain-crumbs':'Captain Crumbs','professor-puddle':'Professor Puddle','tina-torque':'Tina Torque','lucky-lou':'Lucky Lou','pinchy':'Pinchy','ufo':'UFO','car-shopping-cart':'Shopping cart','shopping-cart-wheel':'Lost wheel','tower-gnorman':'Gnorman','sir-floats':'Sir Floats','kevin-the-intern':'Kevin'}.get(n.removesuffix('-worried').removesuffix('-small')) or n.replace('part-','').replace('-',' ').capitalize(),(253,185,42) if new else (251,240,208),font=F(27,'BarlowSemiCondensed-Bold'),anchor='mm',stroke_width=2,stroke_fill=(14,27,40))
  q=im.resize((58,58),Image.LANCZOS);t_=Image.new('RGB',(58,58),(29,51,73));t_.paste(q,(0,0),q);S.paste(t_,(x+85,y+359));S.paste(t_.convert('L').convert('RGB'),(x+187,y+359))
S.save(A+'/icons/overview.jpg',quality=88,optimize=True);print(S.size)
