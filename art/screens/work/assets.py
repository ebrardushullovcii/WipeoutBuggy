import numpy as np,cv2,json,random,os,glob
from PIL import Image,ImageEnhance,ImageFilter,ImageDraw
A='../../';O='../img/'
def tone(i,c=1.12,s=1.18,b=1.0):
    a=i.getchannel('A');r=i.convert('RGB');r=ImageEnhance.Contrast(r).enhance(c);r=ImageEnhance.Color(r).enhance(s);r=ImageEnhance.Brightness(r).enhance(b);r.putalpha(a);return r
def trim(i):
    bb=i.getchannel('A').point(lambda v:255 if v>16 else 0).getbbox();return i.crop(bb)
# backgrounds
B={'drive':'map-coast/renders/drive-open.png','drive-jump':'map-coast/renders/jump-big.png','tank':'map-coast/renders/tank.png','build':'map-coast/renders/defense.png','loot':'map-coast/renders/loot.png','garage':'water-tank/renders/garage.png','gate':'map-coast/renders/gate.png','overview':'map-coast/renders/overview.png','race-start':'race-coast/renders/start.png','race':'rivals/renders/behind.png','race-chaos':'race-coast/renders/chaos.png','race-finish':'race-coast/renders/finish.png','race-map':'race-coast/renders/overview.png','tank-hero':'water-tank/renders/hero.png','attack':'water-tank/renders/attack.png','nana':'drivers/nana-nitro/renders/hero.png','crumbs':'drivers/captain-crumbs/renders/hero.png','buggy-side':'hero-buggy/renders/side.png','wipeout':'rivals/renders/wipeout.png'}
for k,f in B.items():Image.open(A+f).convert('RGB').save(f'{O}bg/{k}.jpg',quality=90)
# towers
E={'gusto-a2':[(.86,.4,1,1)],'gusto-a3':[(0,.4,.08,1)],'gusto-a5':[(0,.38,.2,1)],'gusto-b3':[(0,.5,.12,1)],'cannon-b3':[(0,.5,.14,.86)],'cannon-a5':[(0,.55,.1,.95)],'cannon-a6':[(.8,.36,1,.75)],'cannon-b4':[(.86,.6,1,.9)],'livewire-a1':[(.78,.86,1,1)],'livewire-b1':[(.78,.88,1,1)]}
for t in ['cannon','freezer','livewire','gusto']:
    for p in 'ab':
        for n in range(1,7):
            k=f'{t}-{p}{n}';f='cuts/t-cannon-a6x1.png' if k=='cannon-a6' else f'cuts/t-{k}.png'
            i=Image.open(f).convert('RGBA');a=np.array(i);h,w=a.shape[:2]
            if t!='freezer':
                hsv=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2HSV);g=(hsv[...,0]>32)&(hsv[...,0]<76)&(hsv[...,1]>70)
                g=cv2.dilate(g.astype(np.uint8),np.ones((3,3)));a[...,3][g>0]=0
            for x0,y0,x1,y1 in E.get(k,[]):a[int(y0*h):int(y1*h),int(x0*w):int(x1*w),3]=0
            m=(a[...,3]>30).astype(np.uint8);n_,l,s,_=cv2.connectedComponentsWithStats(m);big=s[1:,4].max()
            for q in range(1,n_):
                if s[q,4]<big*.006:a[...,3][l==q]=0
            trim(Image.fromarray(a)).save(f'{O}towers/{k}.png')
    i=Image.open(f'cuts/{t}-00.png').convert('RGBA');a=np.array(i);h,w=a.shape[:2]
    if t in('cannon','livewire'):a[int(.88*h):,:int(.1*w),3]=0
    m=(a[...,3]>30).astype(np.uint8);n_,l,s,_=cv2.connectedComponentsWithStats(m);
    for q in range(1,n_):
        if s[q,4]<s[1:,4].max()*.01:a[...,3][l==q]=0
    trim(Image.fromarray(a)).save(f'{O}towers/{t}-0.png')
for f in glob.glob('sprites/cannon-*.png'):
    tone(trim(Image.open(f))).save(f'{O}towers/3d-{os.path.basename(f)}')
for s in range(4):tone(trim(Image.open(f'sprites/tank-front-{s}.png')),1.15,1.25).save(f'{O}props/tank-{s}.png')
# drivers, rivals
for d,bx in (('nana',(150,0,760,440)),('crumbs',None)):
    i=trim(Image.open(f'cuts/{d}.png').convert('RGBA'));i.save(f'{O}drivers/{d}.png');print(d,i.size)
V=Image.open(A+'rivals/renders/variations.png').convert('RGB')
for n,x,y,r in [('squall',351,250,92),('lime',679,300,62),('plum',921,300,62),('tug',1243,262,92),('jett',356,540,84),('ria',780,540,76),('soda',1219,545,84)]:
    V.crop((x-r,y-r,x+r,y+r)).resize((160,160),Image.LANCZOS).save(f'{O}rivals/{n}.jpg',quality=92)
for n in ('duck','duckhead','itembox','chest-open','buggy'):
    i=trim(Image.open(f'cuts/{n}.png').convert('RGBA'))
    if n=='duck':
        a=np.array(i);a[int(.80*a.shape[0]):,:,3]=0;i=trim(Image.fromarray(a))
    i.save(f'{O}props/{n}.png')
for k in('surfer','breaker'):
    tone(trim(Image.open(f'cuts/{k}.png').convert('RGBA')),1,1).save(f'{O}props/{k}.png')
# icons
for f in glob.glob(A+'weapons-and-items/icons/*.png'):Image.open(f).resize((256,256),Image.LANCZOS).save(O+'icons/'+os.path.basename(f))
