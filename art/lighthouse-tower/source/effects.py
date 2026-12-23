# Loose pieces the game switches on. Runs inside build.py.
def cone(L,r0,r1,m,n=28,k=6):return lat(E+F*(R+.05),F,[(L*j/k,r0+(r1-r0)*j/k) for j in range(k+1)],m,n,False)
start();cone(30,.46,2.3,light);cone(30,.30,1.35,light);cone(30,.10,.42,hot,12);done('GL_FX_Beam',E+F*(R+.05),'GL_Eye')
start()
for r0,r1,m,z in((1.75,2.2,glow,.03),(0,1.45,hot,.05)):
 n=40;G.vs.append(Z*z);i0=len(G.vs)-1
 if r0:join([[polar(tau*i/n)*r+Z*z for i in range(n)] for r in(r1,r0)],m,n,True,False)
 else:
  b=len(G.vs);G.vs.extend([polar(tau*i/n)*r1*(1+.07*cos(tau*i/n*10))+Z*z for i in range(n)])
  for i in range(n):face([i0,b+i,b+(i+1)%n],m)
def tongue(p,h,r,m,lean=0,ph=0):pipe([V(p)+V((sin(ph+t*4)*.16*h*t+lean*t*t*h,cos(ph+t*3)*.10*h*t,h*t)) for t in[j/6 for j in range(7)]],[r*(.75+.9*t-1.62*t*t)+.004 for t in[j/6 for j in range(7)]],m,8)
for i in range(12):a=tau*i/12;d=polar(a)*1.6;tongue(d+Z*.02,.55+.35*(i%3==0)+.15*(i%2),.24,flame,0,i*1.7)
done('GL_FX_Spot',O,'GL_Root')
start()
for x,y,h,r in((0,0,.8,.2),(-.2,.03,.55,.15),(.2,.02,.62,.15),(.07,-.14,.4,.12)):tongue((x,y,0),h,r,flame,0,x*9)
puffs([(V((.03,.22,.86)),.11),(V((-.09,.36,1.06)),.15),(V((.08,.52,1.22)),.13),(V((-.03,.70,1.44)),.18),(V((.12,.90,1.60)),.12)],cream,9,6);done('GL_FX_Burn',O,'GL_Root')
start();lat(E+F*(R+.05),F,[(0,.5),(6.1-R-.45,GR-.35)],light,36,False);done('S3_FX_Beam',E+F*(R+.05),'GL_Eye')
start();lat(GC,F,[(.05,GR-.15),(8,GR*.68),(16,GR*.36),(24,.12)],light,36,False);lat(GC,F,[(.05,GR*.45),(24,.1)],light,24,False);lat(GC,F,[(10,.02),(24,.14)],hot,10,False);done('S3_FX_Focus',GC,'S3_Glass')
start()
for i,(r,z) in enumerate(((1.5,.6),(2.0,1.5),(2.5,2.5))):
 c=hb+rx*(7.8+z)
 for j in range(3):
  a0=tau*j/3+i*.5;pipe([c+(u*cos(a0+t)+v*sin(a0+t))*r for t in[1.5*k_/10 for k_ in range(11)]],[.02+.14*sin(pi*k_/10) for k_ in range(11)],cream if i%2 else sun,8)
done('L5_FX_Honk',hb+rx*7.7,'L5_Horn')
