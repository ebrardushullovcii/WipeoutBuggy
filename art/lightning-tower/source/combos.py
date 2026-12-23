# every mixed-path combination, for looking at. env: P=a|b
exec(open('stage.py').read())
L=[(s_,o) for o in range(1,7) for s_ in(1,2)] if os.getenv('P','a')=='a' else [(s_,o) for s_ in range(3,7) for o in(1,2)]
bloom();beach(40,75,50,(34,-20,8),20,60);backdrop(120,60,(9,1,8),100,22,(5,1,5));lights((.70,-.34,.5),((-16,-26,26),9000,14),((10,16,26),9000,12))
n=len(L)//2;car.hide_render=True;B['Backdrop'].hide_render=False
for i,(a,b_) in enumerate(L):tower(a,b_,V(((i%n-(n-1)/2)*10.6,0,(1-i//n)*27)),head=-4,jaw=4,extra={'O5_Arm':('Z',-30)})
s.render.resolution_y=1400;shoot('combos-'+os.getenv('P','a'),(0,-110,28),(0,0,25),58,False,0)
