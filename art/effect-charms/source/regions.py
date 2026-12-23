# One 1024 picture for everything in this folder. name: (x, y, w, h) in half pixels (0 to 2048), because the kit counts that way. Origin top left.
SW = {  # name: (bottom colour, top colour)
 'cream':('e8d3a8','fff6de'),'white':('dfe6e6','ffffff'),'navy':('10243c','23466a'),'ink':('0a121f','1a2840'),'orange':('e2560f','ffa02a'),'yellow':('f59a06','ffd63c'),'red':('c0181f','ff4a40'),'coral':('e23a2c','ff7a58'),
 'teal':('04706c','17b8a6'),'aqua':('3aa8e0','c4f0ff'),'gold':('d98a08','ffd850'),'steel':('5d6f80','cfdbe4'),'dark':('222d3a','4a5a6a'),'green':('2c8a34','63c948'),'greendk':('1f6a2c','3f9a3a'),'pink':('ee5a9a','ffa6cc'),
 'bun':('c8762a','f3b45e'),'crumb':('f0cf8c','fff0c6'),'wurst':('9c2a16','e2542e'),'rope':('b08a50','f2dcaa'),'wood':('9a5a28','e6ad62'),'tennis':('b8cc10','eaff52'),'skin':('d07a4a','f2ac7c'),'soil':('3a2010','6a4020'),
 'wet':('123c66','2c6c9c'),'note':('f2b800','ffe45a'),'spine':('ffe9b0','fffdf0'),'mouth':('3a0a1c','7a1836'),
}
R = {}
for i, k in enumerate(SW): R[k] = ((i % 16) * 128, (i // 16) * 128, 128, 128)
R.update({'sockA':(0,256,512,512),'sockB':(512,256,512,512),'sockwet':(1024,256,512,512),'page':(1536,256,512,640),
 'card':(0,768,512,360),'card7':(512,768,512,360),'kick':(1024,768,512,512),'hugs':(0,1128,1024,192),'cactus':(0,1320,1024,512),'cover':(1536,896,512,640),
 'tag':(1024,1280,512,256),'check':(1024,1536,512,256),'fuzz':(1536,1536,256,256),'plaster':(1792,1536,256,128),'mustard':(1792,1664,256,128)})
