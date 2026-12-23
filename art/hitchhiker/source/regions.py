# Where everything sits in the 2048 picture: x, y, width, height from the top left. The three maps share this layout.
SW=('foam','foamln','foamdk','pack','packdk','packlt','strap','steel', 'dark','wood','cup','croc','crocbl','crocdk','ink','tooth',
    'vest','vestdk','band','hair','hairdk','boot','bootdk','sock', 'mat','tent','tentdk','rope','cream','tie','glass','frame',
    'bottle','cactus','hat','hatdk','duck','beak','eyew','pan')
R={k:((i%8)*128,1024+(i//8)*128,128,128) for i,k in enumerate(SW)}
R.update({'body':(0,0,1024,1024),'bodysw':(1024,0,256,256),        # the crowd's own layout for one look, without hair and board
 'card':(1280,0,768,512),'tank':(1280,512,768,384),'roll':(1024,256,256,512),'spiral':(1024,768,256,256),'tentside':(1024,1024,512,256),'patchA':(1536,896,256,256),'patchB':(1792,896,256,256),
 'scales':(1024,1280,256,256),'plaid':(1280,1280,256,256),'case':(1536,1152,512,384)})
