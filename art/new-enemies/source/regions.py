# One 2048 picture for all new enemies. One more for the desert, with the same layout.
SW = {  # name: (bottom colour, top colour, roughness, metallic, colours in the desert or None)
 'ringa':('c4141c','ff4038',.16,0,('0a55b4','2f9af4')),'ringb':('dfe8ea','ffffff',.16,0,None),'rope':('c89a5a','f4dcae',.8,0,None),'cap':('c4141c','ff4038',.22,0,('0a55b4','2f9af4')),
 'white':('dfe6e6','ffffff',.35,0,None),'cream':('e6cfa2','fff4d8',.5,0,None),'navy':('0b1b30','1c3a58',.4,0,None),'ink':('070d18','131e30',.45,0,None),
 'orange':('e2560f','ffa02a',.4,0,None),'yellow':('f59a06','ffd63c',.3,0,None),'red':('b5161d','f8413a',.4,0,None),'teal':('04706c','17b8a6',.4,0,None),
 'gold':('d07c06','ffcf38',.26,.35,None),'steel':('8494a2','e2ecf2',.22,.75,None),'dark':('2a3542','5a6a7a',.4,.5,None),'wood':('7a3e18','cc8444',.6,0,None),
 'neon':('d2dc06','f8ff3c',.3,0,None),'neondk':('a4b400','dcea14',.35,0,None),'foam':('e2502c','ff8a5c',.75,0,None),'foamdk':('b8341a','e8623c',.75,0,None),
 'sponge':('f0c21a','ffe868',.9,0,None),'scour':('1e7a3c','3cb060',.95,0,None),'glass':('6fd0f0','d8f8ff',.06,0,None),'rubber':('10141c','2b3440',.7,0,None),
 'mouth':('2a0716','6d1230',.5,0,None),'tongue':('d53a55','ff8a92',.35,0,None),'zinc':('dfeef6','ffffff',.7,0,None),'brow':('0c0f18','2a2430',.6,0,None),
 'card':('b07c3e','e0b070',.85,0,None),'board1':('1f7fd0','56b8ff',.35,0,None),'board2':('e2560f','ffa02a',.35,0,None),'coral':('e23a2c','ff7a58',.4,0,None),'mitt':('d01a1e','ff4a34',.7,0,None),
}
R={}
for i,k in enumerate(SW):R[k]=((i%16)*128,512+(i//16)*128,128,128)
R.update({
 'look1':(0,0,1024,512),'look2':(1024,0,1024,512),
 'paper':(0,768,512,256),'boss':(512,768,512,384),'help':(1024,768,384,256),'grate':(1408,768,256,256),'capA':(1664,768,192,192),'capB':(1856,768,192,192),
 'stripe':(0,1024,256,128),'patch':(256,1024,128,128),'one':(384,1024,128,128),
 'dizzy':(1024,1024,128,128),'medal':(1152,1024,128,128),'mitt':(1280,1024,128,128),
})
