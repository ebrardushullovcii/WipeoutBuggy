ran.seed(889)
b=Batch()
for side in [-1,1]:
 for start in [-1.28,1.4]:
  for j in range(66):
   t=rand(.03,1);q=rand(.2,1.2);r=rand(.025,.16)*(1.2-.65*t)
   p=car5.matrix_basis @ V((side*(1.12+q*t*1.86),start+2.43*t,0))
   p.z=.04+(.25+q*.44)*sin(t*pi)*rand(.0,1.51)
   b.ball(p,(r,r,r*1.47),pick([milk,'eaffff','b8ffff','ffffff','83edf7']),6,3)
 for j in range(10):
  u=rand(.4,1.45);l=rand(2,5.6);w=rand(.04,.28)
  b.rows([[car5.matrix_basis@V((side*(1.34+t*u*2.1+q*w*sin(t*pi)),.8+l*t,.27+.04*sin(6*t+j))) for q in [-1,1]] for t in np.linspace(0,1,12)],pick(['ddffff','73f3ff','f1ffff']))
b.save('Skim • spray',spray,actor)
