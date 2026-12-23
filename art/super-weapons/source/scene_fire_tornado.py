# Two dancers on road 1, and nobody near them can stand still. Run by shot.py
FTB=ROOT_+'/fire-tornado.blend';stretch(int(os.getenv('RD','1')),int(os.getenv('I0','330')),look=(15,1.5,3.8),up=6.0)
place(still(FTB,'SauceDancer_Mesh','SauceDancer_Dance',5),CM@Matrix.Translation((-.56,1.835,.78)));q=random.Random(9);HERO=[];HOLES=[]
for m,s_,f,yaw in((20,-5.2,8,12),(35,6.5,32,-10)):p=road(m,s_)[0];place(still(FTB,'FireTornado_Mesh','FireTornado_Loop',f),facing(p,CAM,yaw=yaw));HERO.append((p+Z*7,3.6));HOLES.append((m,s_,5.4))
KP=[]
for m,s_,n in((20,-5.2,22),(35,6.5,20)):
 for i in range(n):
  a=tau*i/n;r_=q.uniform(6.2,9.2);mm,ss=m+r_*cos(a),s_+r_*sin(a)
  if mm<8 or abs(ss)>14:continue
  p=road(mm,ss)[0]
  if any((p-k).length<1.5 for k in KP):continue
  KP.append(p);HOLES.append((mm,ss,.75));kid(facing(p,road(m,s_)[0] if q.random()<.35 else CAM,yaw=q.uniform(-35,35)),'Surfer_Flamenco',1+(int(a*4)+q.randrange(4))%24)
crowd(170,HOLES,HERO,near=9,far=66)
views('fire-tornado')
