# All five big and odd enemies as racing cars on road 3, from the driving camera. First: kart_pictures.py bake. Then: shared.py shot.py kart-race
KP=ROOT_+'/work/karts-posed.blend';CB=ROOT_+'/crab-bombers.blend';stretch(3,int(os.getenv('I0','430')),back=9.4,look=(15,1.5,float(os.getenv('LOOK','2.6'))),up=float(os.getenv('UP','5.2')));HERO=[];FN=[];q=random.Random(5)
place(still(CB,'CrabTower_Mesh','Tower_Launch',11),CM@Matrix.Translation((0,2.42,.50)));place(still(CB,'CrabTower_HitchArms'),CM@Matrix.Translation((0,2.42,.50)))
def kart(who,m,s_,yaw,clip='Kart',f=3,r=2.4):
 p=road(m,s_)[0];M=lay(p,Matrix.Rotation(radians(yaw),3,'Z')@(CAM-p),1.0);L=lib(KP);i=0
 while '%s_%s_%d_%d'%(who,clip,f,i) in L:place(L['%s_%s_%d_%d'%(who,clip,f,i)].data,M);i+=1
 FN.append((m,s_,r+.4));HERO.append((p+Z*1.3,r*.7))
def small(m,s_,yaw,clip='Surfer_Kart',f=5):p=road(m,s_)[0];M=lay(p,Matrix.Rotation(radians(yaw),3,'Z')@(CAM-p),1.2);kid(M,clip,f);place(still(SS,'Extra_KartKit',clip,f),M);FN.append((m,s_,2.0));HERO.append((p+Z*1.2,1.0))
def bomber(m,s_,h,clip,f,yaw,roll):p=road(m,s_)[0]+Z*h;place(still(CB,'CrabBomber_Mesh',clip,f),facing(p,CAM,yaw=yaw,roll=roll));HERO.append((p,2.4))
kart('tower-breaker',7.5,-2.9,-24);kart('small-surfer',2.9,5.2,-24,'Kart',9,1.3);kart('car-hunter',9.0,5.4,40);kart('crowd-carrier',14.5,-6.4,-24);kart('kite-surfer',15.5,.6,24);kart('small-surfer',4.0,-6.6,30,'KartWheelie',4,1.3)
small(25,-3.0,18);small(24,7.5,-26,'Surfer_KartWheelie',9);bomber(38,8.5,11.5,'Bomber_Fly',3,-16,6)
crowd(150,FN,HERO,near=16,far=66)
views('kart-race',lens=29)
