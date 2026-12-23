# All fifteen with their mix, at 300 px and at the 58 px of the driving screen, in colour and gray -> ../overview.jpg. python overview.py
import os
from PIL import Image,ImageDraw,ImageFont
from finish import SET,R
F=lambda s,f='BowlbyOne-Regular':ImageFont.truetype(f'{os.path.dirname(R)}/screens/fonts/{f}.ttf',s);COL=((12,135,132),(29,51,73),(196,164,112))
cw,ch,m=380,480,30;S=Image.new('RGB',(5*cw+2*m,3*ch+130),(14,27,40));d=ImageDraw.Draw(S);d.text((m+6,24),'Fifteen reactions',(251,240,208),font=F(54))
for i,(n,(a,b,*_)) in enumerate(SET.items()):
 x,y=m+i%5*cw,110+i//5*ch;d.rounded_rectangle((x+5,y,x+cw-5,y+ch-12),20,COL[0],(251,240,208),3);im=Image.open(f'{R}/icons/{n}.png').convert('RGBA');q=im.resize((300,300),Image.LANCZOS);S.paste(q,(x+40,y+10),q)
 d.text((x+cw/2,y+332),n.replace('-',' ').title(),(251,240,208),font=F(26),anchor='mm',stroke_width=3,stroke_fill=(14,27,40));d.text((x+cw/2,y+364),f'{a} + {b}',(251,240,208),font=F(26,'BarlowSemiCondensed-Bold'),anchor='mm')
 for j,(c,g) in enumerate(((COL[1],0),(COL[2],0),(COL[1],1),(COL[2],1))):
  t=Image.new('RGB',(74,74),c);q=im.resize((58,58),Image.LANCZOS);t.paste(q,(8,8),q);S.paste(t.convert('L').convert('RGB') if g else t,(x+30+j*82,y+384))
S=S.resize((1600,1282),Image.LANCZOS);S.save(R+'/overview.jpg',quality=74,optimize=True);print(S.size)
