from PIL import Image
W=165;S=Image.new('RGB',(W*12,250*4+330),(245,120,60))
def put(f,x,y,w,h):
    try:i=Image.open(f)
    except Exception:return
    i.thumbnail((w,h));S.paste(i,(x,y),i.convert('RGBA'))
for r,t in enumerate(['cannon','freezer','livewire','gusto']):
    for q,p in enumerate('ab'):
        for c in range(6):put('cuts/t-cannon-a6x1.png' if (t,p,c)==('cannon','a',5) else f'cuts/t-{t}-{p}{c+1}.png',(c+6*q)*W,r*250,W-4,245)
for k,n in enumerate(['cannon-00','freezer-00','livewire-00','gusto-00','nana','crumbs','buggy','buggy-rear','wipeout','surfer','breaker','tank']):put(f'cuts/{n}.png',k*W,1000,W-4,325)
S.save('c-all.jpg',quality=88)
