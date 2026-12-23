offset=H*Z-38*Y;bn='head';group='Portrait'
def pivot(key,p,axis,parent='head'):
 global bn
 bn=key;bind[key]=(V(p)+offset,V(p)+offset+axis,parent)
def cheeks(v,t,i):
 x=abs(v.x);z=v.z
 if abs(t)<1.53:v.y+=-18*exp(-((x-129)/39)**2-((z+48)/32)**2)+4*exp(-((x-91)/12)**2-((z+78)/18)**2)
 return v
body(profile,'face',48,vs=[(r[0]+177)/362 for r in profile],extra=cheeks)
ball((0,-186,-22),(31,39,30),'nose',16,8)
ball((-5,-222,-11),(14,4,6),'tan',8,4)
for d in [-1,1]:
 ball((d*21,-216,-33),(6,4,5),'line',7,4)
for d,side in [(-1,'.R'),(1,'.L')]:
 C=V((d*78,-155,17));Q=R('Z',d*21)
 def at(x,y,z):return C+Q@V((d*x*.91,y,z*.93))
 pivot('eye'+side,C,Z*46)
 ball(at(-3,-8,0),(47,39,47),'lash',16,8,Q)
 ball(at(-4,-13,-1),(45,40,44),'white',18,10,Q)
 pivot('iris'+side,C,Z*26)
 prev=[]
 for rr in [0,.43,.75,1]:
  row=[]
  for j in range(18):
   a=j*tau/18;u=rr*cos(a);v=rr*sin(a);x=u*28-13*d;z=v*29+1
   row.append((vert(C+Q@V((x-3.64*d,-55+40*(1-sqrt(max(.01,1-(x/45)**2-(z/44)**2))),z-.93))),(.5+.5*u,.5+.5*v)))
   if rr==0:break
  if prev:
   for j in range(18):
    ix=dict([prev[(j-1)%len(prev)],row[j-1],row[j],prev[j%len(prev)]])
    face(list(ix),'iris',list(ix.values()))
  prev=row
 h=d*7-4
 pivot('brow'+side,at(0,0,73),Z*29)
 tube([at(-49,-11,48+h),at(-30,-12,53+h),at(-8,-11,63+h),at(20,-13,68+h),at(41,-9,60+h),at(56,-14,61+h)],[4,13,16,14,9,0],'hair',9,Y)
 # Waxed tips bounce when the buggy hits a bump
 pivot('whisker'+side,(d*21,-197,-47),X*d*85)
 path=[V((d*x,y,z-6)) for x,y,z in [(7,-184,-46),(34,-197,-48),(69,-198,-54),(100,-189,-54),(128,-178,-45),(144,-169,-24),(140,-166,-4),(126,-165,2),(117,-167,-8)]]
 tube(path,[(12,6),(19,14),(17,14),(16,12),(14,11),(11,10),(8,7),(5,5),(0,0)],'hair',10,Y)
 tube([p-Y*r+Z*4 for p,r in zip(path,[12,18,16,15,13,10,7,4,0])],[0,3,3,3,3,2,1,1,0],'brow',5,Y)
bn='head'
tube([(0,-160,-145),(0,-160,-162),(0,-155,-177),(0,-152,-201)],[(39,15),(38,18),(27,18),(0,0)],'hair',10,X)
