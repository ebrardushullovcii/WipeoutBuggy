# Draws the logo from Bowlby One outlines and writes img/logo.svg and js/logo.js (the same drawing, with ids so the eyes can move).
# Run from screens/ with fonttools installed.
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
from math import *
F=TTFont('fonts/BowlbyOne-Regular.ttf');GS=F.getGlyphSet();CM=F.getBestCmap();UPM=F['head'].unitsPerEm
INK,CREAM,RED,MUS,TEAL,WATER,CREST,FOAM='#0E1B28','#FBF0D0','#F24A22','#FDB92A','#0C8784','#2B86DC','#57B4F5','#CFF1FF'
def bounds(c):
    p=BoundsPen(GS);GS[CM[ord(c)]].draw(p);return p.bounds
def glyph(c,cx,cy,k,rot=0,sx=1):
    """Path of a letter whose box centre lands on cx, cy. k = pixels per cap height."""
    x0,y0,x1,y1=bounds(c);H=bounds('H')[3];s=k/H;a=radians(rot);mx,my=(x0+x1)/2,H/2
    co,si=cos(a)*s,sin(a)*s
    p=SVGPathPen(GS,lambda v:f'{v:.1f}'.rstrip('0').rstrip('.'))
    # font y is up, svg y is down
    GS[CM[ord(c)]].draw(TransformPen(p,(co*sx,si*sx,si,-co,cx-co*sx*mx-si*my,cy-si*sx*mx+co*my)));return p.getCommands()
def width(c,k):x0,_,x1,_=bounds(c);return (x1-x0)*k/bounds('H')[3]
def circ(x,y,r):return f'M{x-r:.1f} {y:.1f}a{r} {r} 0 1 0 {2*r} 0a{r} {r} 0 1 0 {-2*r} 0z'
W,H=1120,640
# ---- WIPEOUT rides the wave: every letter sits on the swell and leans with it
gap=7;top=[];ring=None
raw=sum(1.05 if (i==4) else width(c,1) for i,c in enumerate('WIPEOUT'));K1=(W-120-6*gap)/raw;X=48
swell=lambda x:128-20*sin((x-40)/(W-80)*tau*.95+.5)
for i,c in enumerate('WIPEOUT'):
    w=K1*1.04 if i==4 and c=='O' else width(c,K1);cx=X+w/2;cy=swell(cx);sl=degrees(atan((swell(cx+20)-swell(cx-20))/40))
    if c=='O':ring=(cx,cy,K1*.54,sl)
    elif i==6:top.append(glyph(c,cx+12,cy-2,K1,sl+15))
    else:top.append(glyph(c,cx,cy,K1,sl))
    X+=w+gap
rx,ry,rr,rs=ring
def ring_svg():
    o=''
    for q in range(8):
        a,b=radians(q*45+rs-22.5),radians(q*45+45+rs-22.5);r2=rr*.44;P=lambda r,t:f'{rx+r*cos(t):.1f} {ry+r*sin(t):.1f}'
        o+=f'<path d="M{P(rr,a)}A{rr:.1f} {rr:.1f} 0 0 1 {P(rr,b)}L{P(r2,b)}A{r2:.1f} {r2:.1f} 0 0 0 {P(r2,a)}Z" fill="{RED if q%2 else CREAM}"/>'
    return o+f'<path d="M{rx-rr*.66:.1f} {ry-rr*.42:.1f}A{rr*.78:.1f} {rr*.78:.1f} 0 0 1 {rx-rr*.1:.1f} {ry-rr*.77:.1f}" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="9" stroke-linecap="round"/><circle cx="{rx:.1f}" cy="{ry:.1f}" r="{rr*.44:.1f}" fill="{TEAL}" stroke="{INK}" stroke-width="8"/>'
# ---- BUGGY. The two Gs are the tank's goggles
yb=402;raw2=sum(width(c,1)*.97 for c in 'BUY')+4*.535*.985;K2=(W-104)/raw2;R=K2*.535
wB,wU,wY=(width(c,K2)*.97 for c in 'BUY');gw=2*R*.985
x=(W-(wB+wU+2*gw+wY+4*10))/2+6
xB=x+wB/2;x+=wB+10;xU=x+wU/2;x+=wU+10;g1=x+R;x+=gw+10;g2=x+R;x+=gw+10;xY=x+wY/2
low=[glyph('B',xB,yb,K2,-3,.97),glyph('U',xU,yb+6,K2,2,.97),glyph('Y',xY,yb+4,K2,5,.97)]
ge=yb+2;ri=R*.60
def gee(cx,rot):
    """A G made of a fat ring: open at the upper right, with the bar pointing in under the eye."""
    a0,a1=radians(-38+rot),radians(4+rot);P=lambda r,t:f'{cx+r*cos(t):.1f} {ge+r*sin(t):.1f}'
    by=ge+R*.08;rt=cx+R
    return f'M{P(R,a0)}A{R:.1f} {R:.1f} 0 1 0 {rt:.1f} {ge+R*.12:.1f}L{rt:.1f} {by:.1f}L{cx+ri*.30:.1f} {by:.1f}L{cx+ri*.30:.1f} {ge+R*.36:.1f}L{cx+ri*.80:.1f} {ge+ri*.60:.1f}A{ri:.1f} {ri:.1f} 0 1 1 {P(ri,a0)}Z'
gs=[gee(g1,0),gee(g2,0)]
eyes='';dy=0
for n,cx in enumerate((g1,g2)):
    eyes+=f'<circle cx="{cx:.1f}" cy="{ge:.1f}" r="{ri*.93:.1f}" fill="{CREAM}" stroke="{INK}" stroke-width="9"/><g class="lg-eye"><circle cx="{cx:.1f}" cy="{ge:.1f}" r="{ri*.52:.1f}" fill="{TEAL}"/><circle cx="{cx:.1f}" cy="{ge:.1f}" r="{ri*.32:.1f}" fill="{INK}"/><circle cx="{cx+ri*.18:.1f}" cy="{ge-ri*.2:.1f}" r="{ri*.15:.1f}" fill="#fff"/></g>'
brow=lambda cx,r:f'<rect class="lg-brow" x="{cx-R*.46:.1f}" y="{ge-R-R*.26:.1f}" width="{R*.92:.1f}" height="{R*.27:.1f}" rx="{R*.135:.1f}" transform="rotate({r} {cx:.1f} {ge-R-20:.1f})"/>'
brows=brow(g1+4,11)+brow(g2+4,-13).replace(f'y="{ge-R-R*.26:.1f}"',f'y="{ge-R-R*.36:.1f}"')
# ---- water under WIPEOUT, running behind BUGGY
def wave(dy,amp=1):
    pts=[(x_,swell(x_)+K1*.36+dy) for x_ in range(34,972,18)];return pts
sw=lambda x:swell(x)+K1*.40
wp=[(x_,sw(x_)) for x_ in range(30,W-60,17)]
crest='M'+'L'.join(f'{a} {b:.1f}' for a,b in wp)
ex,ey=wp[-1]
water=crest+f'C{ex+30} {ey-14:.1f} {W-22} {ey-40:.1f} {W-14} {ey-64:.1f}C{W+16} {ey+10:.1f} {W+8} {yb+30} {W-70} {yb+84}C{W*.7} {yb+112} {W*.3} {yb+112} 74 {yb+84}C10 {yb+40} -2 {sw(30)+70:.1f} 30 {sw(30):.1f}Z'
foam='';
import random;q=random.Random(5)
for i,(a,b) in enumerate(wp[1:-1]):foam+=f'<circle cx="{a+q.uniform(-3,3):.1f}" cy="{b+4:.1f}" r="{q.uniform(10,19):.1f}"/>'
streaks=''.join(f'<path d="M{a} {sw(a)+d:.1f}q{l/2} {-10 if a<500 else 12} {l} {3 if a<500 else 8}" />' for a,d,l in ((34,44,52),(48,80,30),(W-92,30,50),(W-74,66,34)))
letters1=''.join(f'<path d="{d}"/>' for d in top);letters2=''.join(f'<path d="{d}"/>' for d in low+gs)
shine=''.join(f'<rect x="{a:.0f}" y="{yb-K2/2-20:.0f}" width="{b:.0f}" height="34" rx="6"/>' for a,b in ((0,xU+wU/2+5),(xY-wY/2-10,wY+60)))+''.join(f'<path d="M{cx-R*.86:.1f} {ge-R*.2:.1f}A{R*.88:.1f} {R*.88:.1f} 0 0 1 {cx+R*.1:.1f} {ge-R*.875:.1f}" fill="none" stroke="#FFD66E" stroke-width="13" stroke-linecap="round"/>' for cx in (g1,g2))
full=[*top,*low,circ(rx,ry,rr),circ(g1,ge,R),circ(g2,ge,R)]
sil=''.join(f'<path d="{d}"/>' for d in full)+f'<path d="{water}"/><path d="M{W-190} 60L{W-60} 90L{W-30} {ey:.0f}L{W-190} {ey+40:.0f}Z"/>'+brows
def svg(cls):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-34 -8 {W+68} 584" class="{cls}" role="img" aria-label="Wipeout Buggy"><defs><clipPath id="lgA">{letters1}</clipPath><clipPath id="lgB">{letters2}</clipPath></defs><g stroke-linejoin="round" stroke-linecap="round">
<g fill="{INK}" stroke="{INK}" stroke-width="52" transform="translate(0 15)">{sil}</g><g fill="{INK}" stroke="{INK}" stroke-width="52">{sil}</g><g fill="{CREAM}" stroke="{CREAM}" stroke-width="35">{sil}</g>
<g class="lg-water"><path d="{water}" fill="{WATER}" stroke="{INK}" stroke-width="10"/><g fill="{CREST}" stroke="none">{foam.replace('cy="','cy="').replace('r="','r="')}</g><g fill="none" stroke="{CREST}" stroke-width="9">{streaks}</g></g>
<g class="lg-top"><g fill="{INK}" stroke="{INK}" stroke-width="22">{letters1}{f'<path d="{circ(rx,ry,rr)}"/>'}</g><g fill="{INK}" transform="translate(0 7)" stroke="{INK}" stroke-width="20">{letters1}</g><g fill="#D9C48C">{letters1}</g><g clip-path="url(#lgA)"><g fill="{CREAM}" transform="translate(0 -9)">{letters1}</g></g><g class="lg-ring">{ring_svg()}</g></g>
<g class="lg-low"><g fill="{INK}" stroke="{INK}" stroke-width="24">{letters2}{f'<path d="{circ(g1,ge,R*.9)}"/><path d="{circ(g2,ge,R*.9)}"/>'}</g><g fill="{INK}" transform="translate(0 9)" stroke="{INK}" stroke-width="22">{letters2}</g>{eyes}<g fill="#E08A12">{letters2}</g><g clip-path="url(#lgB)"><g fill="{MUS}" transform="translate(0 -12)">{letters2}</g><g fill="#FFD66E">{shine}</g></g>
<g fill="{RED}" stroke="{INK}" stroke-width="10">{brows}</g></g></g></svg>'''
open('img/logo.svg','w').write(svg('logo'))
open('js/logo.js','w').write('/* made by work/logo.py, do not edit by hand */\nconst LOGO=`'+svg('logo')+'`;\n')
print('logo ok',round(g1),round(g2),round(R))
