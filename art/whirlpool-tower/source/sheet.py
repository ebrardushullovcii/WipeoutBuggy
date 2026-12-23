"""Where everything sits on the one colour map (4096 px). Shared by paint.py and kit.py. x, y, w, h in pixels from the top left."""
SIZE=4096;T=512
TILES={'whirl':(0,0,1536,1536),'bowl':(1536,0,2560,768),'cistern':(1536,768,1024,768),'crest':(2560,768,768,768),'plate':(3328,768,768,768)}
ROWS=['porc porc2 gold brass purple velvet navy teal','orange red ivory steel chrome iron rub mouth','hole foam spill glow paper napkin ermine tongue','iris spiral gauge flush card10 cardJ cardQ cardK','cardA marble sail wood fish hazard mat pink']
for r,row in enumerate(ROWS):
 for i,n in enumerate(row.split()):TILES[n]=(i*T,1536+r*T,T,T)
NAMES=list(TILES)
