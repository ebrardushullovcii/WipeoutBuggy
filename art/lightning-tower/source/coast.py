def palm(x,y,h,lean,parent=stage):
 def pt(t):return V((x+lean*t**1.59,y+.49*sin(t*4.1),h*t-.155))
 for i in range(15):
  cylinder('Trunk',pt(i/15),pt((i+1)/15),.049*h*(1-i*.034),'Palm bark' if i%3 else 'Palm rings',.044*h*(1-i*.034),10,parent)
 for j in range(15):
  theta=2.399*j;d=polar(theta);v=V((d.y,-d.x,0));l=h*rand(.44,.763);b=1.01-j*.068
  pts=[]
  for k in range(15):
   t=k/14;w=.118*l*sin(pi*t)**.71*(.36 if random.random()<.21 else 1);c=pt(1)+l*(d*t+Z*t*(b-.78*t))
   pts.extend([c+w*v,c+Z*w*.64,c-w*v])
  raw('Palm',pts,[(k*3+i,k*3+i+1,k*3+i+4,k*3+i+3) for k in range(14) for i in [0,1]],'Frond '+str(random.randrange(4)),True,parent)
for x,h,c in [] if action or os.getenv("VIEWS")=="detail" else [(-13.74,10.34,2.74),(13.97,8.169,-1.771)]:
 palm(x,4.93,h,c)
 for j in range(9):
  a=x+rand(-2.7,2.7);y=rand(4,7);r=rand(.56,1.46)
  cylinder('Rock',(a,y,-.3),(a+.4,y,rand(.33,1.28)),r,'Stone '+str(random.randrange(4)),r*.58,10,stage)
for x in []:
 for j in range(6):
  a=x+rand(-5,5);y=rand(23,33);r=rand(3.2,6.3);h=rand(.61,1.93)
  cylinder('Cay',(a,y,-.3),(a+.4,y,h),r,'Stone '+str(random.randrange(4)),r*.58,10,stage)
  cylinder('Crown',(a+.4,y,h-.4),(a+.35,y,h+.19),r*.66,'Frond '+str(random.randrange(4)),r*.56,10,stage)
