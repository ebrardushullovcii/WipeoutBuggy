# One 2048 picture for the dam's special surfers. The two bodies sit where they do in ../../new-enemies/source/regions.py, the rest is new.
SW = {  # name: (bottom colour, top colour, roughness, metallic)
 'ringa':('4a12a8','8a35f2',.10,0),'ringb':('e4def6','ffffff',.10,0),'dog':('5a18c0','a050ff',.09,0),'cap':('4a12a8','8a35f2',.12,0),'pink':('e0287e','ff6ab0',.14,0),'nose':('c4141c','ff4038',.10,0),
 'white':('dfe6e6','ffffff',.35,0),'cream':('e6cfa2','fff4d8',.5,0),'navy':('0b1b30','1c3a58',.4,0),'ink':('070d18','131e30',.45,0),'yellow':('f59a06','ffd63c',.3,0),'red':('b5161d','f8413a',.4,0),
 'gold':('d07c06','ffcf38',.24,.35),'steel':('8494a2','e2ecf2',.22,.75),'dark':('2a3542','5a6a7a',.4,.5),'wood':('4a1c10','8e4422',.45,0),'rubber':('10141c','2b3440',.6,0),'rope':('c89a5a','f4dcae',.8,0),
 'neon':('f0e800','fbff3a',.6,0),'neondk':('c9b400','f2e000',.7,0),'bronze':('1c8672','5fe0bc',.42,.25),'bronzedk':('0d4f46','1f8672',.5,.25),'velvet':('8c0c1e','d8203a',.85,0),'candle':('f0e2c0','fffbea',.5,0),
 'flame':('ff8a10','fff6a0',.6,0),'crystal':('7fd6f2','f2fdff',.05,0),'zinc':('dfeef6','ffffff',.5,0),'brow':('0c0f18','2a2430',.6,0),'bin':('8a9aa6','e6eff4',.30,.45),'bindk':('28323c','46545f',.55,.3),
 'rib':('6a7a86','b4c2cc',.32,.45),'book1':('c41a1a','f04a3a',.6,0),'book2':('1550b4','3a86f0',.6,0),'page':('d8c8a0','fff6dc',.85,0),'paper':('d8d2c4','fffaf0',.85,0),
}
R = {}
for i,k in enumerate(SW):R[k]=((i%16)*128,512+(i//16)*128,128,128)
R.update({
 'look1':(0,0,1024,512),'look2':(1024,0,1024,512),
 'sign':(0,1024,768,512),'help':(768,1024,384,256),'plug':(768,1280,256,256),'cushion':(1152,1024,256,256),'lid':(1408,1024,384,384),'cover1':(1792,1024,192,288),'cover2':(1792,1312,192,288),'patch':(1024,1280,128,128),'plume':(0,1536,768,512),
})
