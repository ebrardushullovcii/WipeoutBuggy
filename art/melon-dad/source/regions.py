# One 2048 picture for the melon dad, his basket, the melon and the splat. The same layout for coast, desert and dam.
SW = {  # name: (bottom colour, top colour, roughness, metallic). LOOK in paint.py changes some of them for the desert and the dam
 'band':('d8402c','f86a4c',.7,0),'trim':('e8d8b0','fff6dc',.6,0),'hair':('4a2412','8a4a26',.42,0),'brow':('3e1d0e','6e381c',.5,0),'lash':('1a0c12','2c1620',.5,0),'white':('e8ecec','ffffff',.28,0),
 'nose':('e8563e','ff8a6c',.40,0),'frame':('0e141c','2a3440',.3,0),'sole':('5a3018','8a5428',.7,0),'sandal':('6a3a1c','a0622c',.6,0),'buckle':('c89020','ffd860',.25,.6),
 'sock':('d4d8d6','ffffff',.85,0),'sockband':('c42a24','f04a3c',.85,0),'rope':('c89a5a','f4dcae',.8,0),'strap':('7a4420','b87238',.65,0),'cane':('a8692c','e0a858',.65,0),'canedk':('4a2810','7a4820',.8,0),
 'stem':('5a6a1c','a8b84a',.7,0),'rind':('dcecc0','f6ffe0',.45,0),'seed':('140c08','2c1c12',.3,0),'juice':('e8383c','ff6a64',.12,0),'drop':('a8dcf4','f0fcff',.05,0),'ink':('0e1420','1c2636',.5,0),
 'card':('c89a5c','ecc88c',.85,0),'lip':('8a2c24','b4483a',.45,0),
}
R = {}
for i,k in enumerate(SW):R[k]=((i%16)*128,1280+(i//16)*128,128,128)
R.update({
 'face':(0,0,1024,512),'shirt':(1024,0,1024,512),
 'melonA':(0,512,512,256),'melonB':(512,512,512,256),'sign':(1024,512,512,256),'wicker':(1536,512,512,256),
 'shorts':(0,768,512,256),'hat':(512,768,512,256),'splash':(1024,768,512,512),'flesh':(1536,768,256,256),'eye':(1792,768,256,256),
 'arm':(0,1024,256,256),'skin':(256,1024,256,256),'lens':(512,1024,256,256),'back':(768,1024,256,256),'patch':(1536,1024,256,256),'cut':(1792,1024,256,256),
 'belly':(0,1536,1024,512),'extra':(1024,1536,512,512),
})
