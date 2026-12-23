import cv2,numpy as np,sys,os
A='../../';os.makedirs('cuts',exist_ok=True)
def cut(src,out,box,seed=None,it=6,pad=0,extra_bg=None):
    im=cv2.imread(A+src);x0,y0,x1,y1=box;x0=max(0,x0);y0=max(0,y0);x1=min(im.shape[1],x1);y1=min(im.shape[0],y1)
    # context border so background colours are learned
    c=60;X0,Y0,X1,Y1=max(0,x0-c),max(0,y0-c),min(im.shape[1],x1+c),min(im.shape[0],y1+c)
    p=im[Y0:Y1,X0:X1];m=np.full(p.shape[:2],cv2.GC_BGD,np.uint8);m[y0-Y0:y1-Y0,x0-X0:x1-X0]=cv2.GC_PR_FGD
    b=np.zeros((1,65));f=np.zeros((1,65));cv2.setRNGSeed(1)
    cv2.grabCut(p,m,None,b,f,it,cv2.GC_INIT_WITH_MASK)
    a=((m==1)|(m==3)).astype(np.uint8)
    n,l,s,ce=cv2.connectedComponentsWithStats(a)
    k=np.zeros_like(a);big=max(s[1:,4]) if n>1 else 0
    cx=(x0+x1)/2-X0
    for i in range(1,n):
        if s[i,4]>big*.012 and abs(ce[i][0]-cx)<(x1-x0)*.42:k|=(l==i).astype(np.uint8)
    # fill small holes
    h=1-k;n,l,s,_=cv2.connectedComponentsWithStats(h)
    for i in range(1,n):
        if s[i,4]<60:k[l==i]=1
    al=cv2.GaussianBlur(cv2.erode(k,np.ones((2,2),np.uint8)).astype(np.float32),(0,0),.8)
    al=np.clip((al-.25)/.6,0,1)
    o=np.dstack([p,(al*255).astype(np.uint8)])
    ys,xs=np.where(al>.05);o=o[ys.min():ys.max()+1,xs.min():xs.max()+1]
    cv2.imwrite(f'cuts/{out}.png',o)
P={
'cannon-a':('water-cannon-upgrades/renders/path-flood.png',[124,334,548,793,1016,1355],[95]*5+[195],210,738),
'cannon-b':('water-cannon-upgrades/renders/path-pressure.png',[131,368,603,841,1083,1357],[100]*5+[150],230,738),
'freezer-a':('freezer/renders/path-blizzard.png',[175,415,655,895,1144,1423],[125]*6,230,755),
'freezer-b':('freezer/renders/path-beam.png',[175,415,655,895,1144,1423],[125]*5+[135],230,755),
'livewire-a':('lightning-tower/renders/path-storm.png',[187,429,676,926,1173,1416],[122]*6,170,778),
'livewire-b':('lightning-tower/renders/path-overcharge.png',[153,398,647,895,1139,1384],[122]*5+[150],200,778),
'gusto-a':('giant-fan/renders/path-hurricane.png',[165,417,674,924,1181,1457],[125]*5+[140],230,752),
'gusto-b':('giant-fan/renders/path-tailwind.png',[165,412,662,921,1176,1435],[122]*5+[140],170,752)}
k=sys.argv[1]
if k in P:
    s,cs,w,t,b=P[k]
    for i,(c,h) in enumerate(zip(cs,w)):cut(s,f'{k}{i+1}',(c-h,t,c+h,b))
if k=='heroes':
    cut('freezer/renders/hero.png','freezer-00',(500,90,1060,925))
    cut('lightning-tower/renders/hero.png','livewire-00',(600,60,1080,950)) 
    cut('giant-fan/renders/hero.png','gusto-00',(600,40,1120,920))
if k=='heroes2':
    cut('water-cannon/renders/hero.png','cannon-00',(590,60,1140,920))
    cut('drivers/nana-nitro/renders/face.png','nana',(100,60,1420,1000))
    cut('drivers/captain-crumbs/renders/face.png','crumbs',(250,60,1250,1000))
