from rembg import new_session,remove
from PIL import Image
import sys,os,numpy as np
A='../../';s=new_session('isnet-general-use');os.makedirs('cuts',exist_ok=True)
J=[('freezer/renders/hero.png','freezer-00',(480,60,1100,960)),('lightning-tower/renders/hero.png','livewire-00',(640,60,1080,960)),('giant-fan/renders/hero.png','gusto-00',(600,40,1160,920)),('water-cannon/renders/hero.png','cannon-00',(590,40,1160,940)),
('drivers/nana-nitro/renders/face.png','nana',(0,40,1600,1000)),('drivers/captain-crumbs/renders/face.png','crumbs',(100,40,1500,1000)),('hero-buggy/renders/hero.png','buggy',(180,20,1380,1000)),
('water-cannon-upgrades/renders/path-flood.png','t-flood6',(1130,190,1580,750)),('freezer/renders/path-blizzard.png','t-bliz3',(530,240,780,760)),('giant-fan/renders/path-hurricane.png','t-hur3',(560,260,800,760)),('lightning-tower/renders/path-storm.png','t-storm3',(560,260,800,790)),
('rivals/renders/wipeout.png','wipeout',(80,60,1300,900))]
for f,n,b in J:
    i=Image.open(A+f).convert('RGB').crop(b);o=remove(i,session=s,post_process_mask=False);bb=o.getchannel('A').point(lambda v:255 if v>20 else 0).getbbox();o.crop(bb).save(f'cuts/{n}.png')
W=330;S=Image.new('RGB',(W*6,840),(245,120,60))
for k,(f,n,b) in enumerate(J):
    i=Image.open(f'cuts/{n}.png');i.thumbnail((W-5,415));S.paste(i,((k%6)*W,(k//6)*420),i)
S.save('c-m.jpg',quality=88)
