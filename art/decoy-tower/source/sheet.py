"""Where everything sits on the one colour map (4096 px). Shared by paint.py and kit.py. x, y, w, h in pixels from the top left."""
SIZE=4096;MURAL_H=1536;T=512
MURAL=(0,0,4096,1536)            # the painted barrel, unrolled. The middle is the front
ROWS=['aqua orange red ivory blue steel gold wood','ply card tape rope yellow pink rub iron','fur curtain awning glow mouth water leaf scorch',
      'premiere:2 real:2 souvenirs:2 tons:2','plate badge iris flame cross hearts mattress photo']
TILES={}
for r,row in enumerate(ROWS):
 x=0
 for n in row.split():
  n,_,k=n.partition(':');k=int(k or 1);TILES[n]=(x,MURAL_H+r*T,T*k,T);x+=T*k
TILES['mural']=MURAL
NAMES=list(TILES)
Z0,Z1,RM=3.0,10.9,3.26           # the mural covers this height; RM turns angles into metres
