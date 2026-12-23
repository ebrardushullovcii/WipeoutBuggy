# Where everything sits in the 2048 picture. The same layout on the coast, in the desert and at the dam, so only the picture changes.
SW = {  # name: (bottom colour, top colour, roughness, metallic, {other colours for desert or dam})
 'plastic':('0b9f9a','2fe0cf',.28,0,{}),'plasticdk':('067a78','14b3a8',.34,0,{}),'yellow':('f0a00c','ffd63c',.32,0,{}),'white':('e4e4da','fffef4',.4,0,{}),
 'ink':('0b1524','1a2b40',.45,0,{}),'hair':('2a1510','4a281a',.6,0,{}),'red':('b5161d','f0403a',.5,0,{}),'pink':('e0567a','ff9ab0',.45,0,{}),
 'wood':('a86a34','e0a868',.7,0,{}),'pencil':('eda010','ffcc30',.4,0,{}),'steel':('8494a2','e2ecf2',.2,.8,{}),'glass':('6fd0f0','d8f8ff',.08,0,{}),
 'sand':('dfa85e','f6cf8c',.95,0,{'Desert':('dcc194','f7e6c2'),'Dam':('75695a','a3947e')}),'sanddk':('b07c40','d8a45e',.95,0,{'Desert':('b8966a','dcc096'),'Dam':('4e453b','766a5b')}),
 'wet':('8c5e30','b8803f',.8,0,{'Desert':('94714c','bd9a70'),'Dam':('3b342d','5a5046')}),'inside':('4a2c16','6e4522',.95,0,{'Desert':('523a26','785a3e'),'Dam':('25201c','3e3730')}),
 'cloth':('16243c','2a4062',.7,0,{'Desert':('5a3420','8a5634'),'Dam':('1c2c46','34507a')}),'trim':('f4ead0','fffaf0',.6,0,{}),'rubber':('e8a410','ffd840',.3,0,{}),'coral':('e8604a','ff9478',.6,0,{'Desert':('3a86a8','68b8d8')}),
 'gold':('d07c06','ffcf38',.26,.4,{}),'green':('2c7a3c','58b45c',.6,0,{'Desert':('4c8a5c','7cb88a')}),'towela':('2a8fd8','62bcf8',.8,0,{}),'towelb':('fff4dc','ffffff',.8,0,{}),
 'lead':('1a1e26','363e4a',.4,0,{}),'rope':('c89a5a','f4dcae',.8,0,{}),'porcelain':('dfe8ea','ffffff',.1,0,{}),'mint':('62c4ac','a4ecd8',.14,0,{}),
}
R={k:((i%16)*128,512+(i//16)*128,128,128) for i,k in enumerate(SW)}
R.update({
 'look':(0,0,1024,512),'wall':(1024,0,640,512),'tower':(1664,0,384,512),
 'sign':(0,768,1024,448),'door':(1024,768,448,512),'permit':(1472,768,256,320),'mat':(1728,768,320,192),'soon':(1728,960,320,256),
 'keep':(0,1216,1024,384),'heap':(0,1600,1024,448),'top':(1024,1280,512,512),'awning':(1536,1280,256,128),'balcony':(1792,1280,256,128),
 'flag':(1536,1408,256,160),'trunks':(1792,1408,256,160),'bucket':(1536,1568,512,224),'spade':(1024,1792,384,256),'permitback':(1408,1792,128,128),
 'bow':(1408,1920,128,128),'shell':(1536,1792,128,128),'star':(1664,1792,128,128),'dots':(1536,1920,128,128),'swing':(1792,1792,256,256),'badge':(1664,1920,128,128),
})
