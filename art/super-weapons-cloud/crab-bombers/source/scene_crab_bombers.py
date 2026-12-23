# Three bombers over the crowd on road 3, from the driving camera. Run by shared.py shot.py crab-bombers
# The camera of the Sharknado picture. BACK=12.6 UP=6.6 LOOK=2.9 shows the airport on the car too
CB=ROOT_+'/crab-bombers.blend';stretch(3,int(os.getenv('I0','430')),back=float(os.getenv('BACK','9.4')),look=(15,1.5,float(os.getenv('LOOK','3.6'))),up=float(os.getenv('UP','6.0')));HERO=[];FN=[];q=random.Random(5)
place(still(CB,'CrabTower_Mesh','Tower_Launch',11),CM@Matrix.Translation((0,2.42,.50)));place(still(CB,'CrabTower_HitchArms'),CM@Matrix.Translation((0,2.42,.50)))
def bomber(m,s_,h,clip,f,yaw,roll,k=1.,tips=False):
 p=road(m,s_)[0]+Z*h;M=facing(p,CAM,yaw=yaw,roll=roll)@Matrix.Scale(k,4);place(still(CB,'CrabBomber_Mesh',clip,f),M);HERO.append((p,2.0))
 if tips:place(still(CB,'CrabBomber_Tips',clip,f),M)
def pit(m,s_,f,yaw=0):p=road(m,s_)[0];place(still(CB,'CrabBomb_Mesh','Bomb_Land',f),lay(p,Matrix.Rotation(radians(yaw),3,'Z')@(CAM-p)));FN.append((m,s_,3.7));HERO.append((p+Z*1.2,1.5))
def fall(m,s_,h,f,yaw):p=road(m,s_)[0]+Z*h;place(still(CB,'CrabBomb_Mesh','Bomb_Fall',f),facing(p,CAM,yaw=yaw))
def kart(m,s_,yaw,clip='Surfer_Kart',f=5):
 p=road(m,s_)[0];M=lay(p,Matrix.Rotation(radians(yaw),3,'Z')@(CAM-p),1.2);kid(M,clip,f);place(still(SS,'Extra_KartKit',clip,f),M);FN.append((m,s_,2.0));HERO.append((p+Z*1.2,1.0))
bomber(13.5,-4.9,6.9,'Bomber_Fly',3,14,-8);bomber(27,10.2,8.4,'Bomber_Drop',9,-24,8);bomber(45,1.2,12.6,'Bomber_Fly',12,4,0)
pit(12.5,3.2,40,8);pit(24,-3.4,11,-10)
fall(27,9.6,4.2,5,-10);fall(30,2.6,5.0,12,14);fall(24,-1.6,3.6,9,-20)
kart(5.6,-4.3,24);kart(8.8,-1.3,-14,'Surfer_KartWheelie',12);kart(7.0,6.6,-34);kart(17.5,.2,18);kart(17,7.6,-26,'Surfer_KartWheelie',9);kart(21.5,2.6,8);kart(14.5,-7.6,40);kart(31,-7,20);kart(33,4.5,-12)
crowd(190,FN,HERO,near=8,far=66)
puffs([road(24+3*cos(t),-3.4+3*sin(t))[0] for t in np.linspace(0,tau,8)[:-1]],.5)
views('crab-bombers')
