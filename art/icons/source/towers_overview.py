# All 108 tier pictures on one sheet, large and at the size of a board tile. python towers_overview.py -> ../towers-overview.png
import os
from PIL import Image,ImageDraw,ImageFont
A=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));F=lambda s,f='BowlbyOne-Regular':ImageFont.truetype(f'{A}/screens/fonts/{f}.ttf',s)
T=[('cannon','Water cannon','Flood','Pressure'),('freezer','Freezer','Blizzard','Ice beam'),('gusto','Giant fan','Hurricane','Tailwind'),('livewire','Lightning tower','Storm','Overcharge'),
 ('ramp','Kicker','Stunt show','Kickboxer'),('lighthouse','Glare','Searchlight','Lookout'),('whirlpool','Gurgle','Spin cycle','Plughole'),('lifeguard','Whistler','Beach patrol','Rescue'),('decoy','Big Phony','Superstar','Stuntman')]
w,h=250,300;S=Image.new('RGB',(12*w+60,90+len(T)*(h+240)),(14,27,40));d=ImageDraw.Draw(S);d.text((30,14),'Upgrade board: 108 tiers, one camera, one light',(251,240,208),font=F(44));B=Image.open(A+'/screens/unreal/tower-tile-back.png').convert('RGB')
for r,(k,n,a,b) in enumerate(T):
 y=90+r*(h+240);d.text((30,y),f'{n}: {a}',(253,185,42),font=F(28));d.text((30+6*w,y),b,(253,185,42),font=F(28))
 for i in range(12):
  im=Image.open(f'{A}/screens/img/towers/{k}-{"ab"[i//6]}{i%6+1}.png').convert('RGBA');x=30+i*w;S.paste(B.resize((w-8,h)),(x,y+44));q=im.resize((h-4,h-4),Image.LANCZOS).crop((((h-4)-(w-8))//2,0,((h-4)+(w-8))//2,h-4));S.paste(q,(x,y+48),q)
  t=Image.new('RGB',(168,182),(29,51,73));t.paste(B.resize((168,112)),(0,70));u=im.resize((190,190),Image.LANCZOS).crop((11,0,179,190));t.paste(u,(0,182+5-190),u);S.paste(t,(x+37,y+h+50))
S.save(A+'/icons/towers-overview.png',optimize=True);print(S.size)
