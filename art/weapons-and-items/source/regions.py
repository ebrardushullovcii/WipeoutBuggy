# Shared atlas layout, 2048 x 2048, origin top left. name: (x, y, w, h)
SW = {  # name: (bottom colour, top colour, roughness, metallic)
 'cream':('e6cfa2','fff4d8',.45,0),'white':('dfe6e6','ffffff',.35,0),'navy':('0b1b30','1c3a58',.38,0),'ink':('070d18','131e30',.45,0),
 'orange':('e2560f','ffa02a',.36,0),'yellow':('f59a06','ffd63c',.34,0),'red':('b5161d','f8413a',.36,0),'coral':('e23a2c','ff7a58',.38,0),
 'teal':('04706c','17b8a6',.38,0),'mint':('3fc4ae','a6f2dc',.4,0),'aqua':('1597cf','5fe0f4',.28,0),'blue':('0f56b8','2f9af0',.32,0),
 'gold':('e08a08','ffd640',.24,.32),'brass':('9a5a12','f0b03c',.27,.85),'chrome':('6d7f8d','e6f1f4',.2,.9),'steel':('445260','8c9caa',.36,.8),
 'shark':('2b5f9c','5aa6e0',.33,0),'sharkdk':('15345f','2d6aa8',.36,0),'belly':('cfdfe6','ffffff',.4,0),'gum':('a51e46','ff6f86',.32,0),
 'mouth':('2a0716','6d1230',.5,0),'tongue':('d53a55','ff8a92',.35,0),'tooth':('f3e6c4','fffdf0',.25,0),'duck':('f7a800','ffe03a',.3,0),
 'beak':('e4480a','ff9226',.34,0),'olive':('27402f','58804f',.5,0),'coco':('4a2411','8f5429',.75,0),'cocolt':('9a5f30','d99a57',.75,0),
 'flesh':('efe3cb','fffdf6',.5,0),'wood':('8a4420','d58a45',.55,0),'bamboo':('a9762b','eecb70',.5,0),'rope':('a88149','ecd6a0',.8,0),
 'rubber':('10141c','2b3440',.75,0),'grey':('6f8494','b9cad4',.5,0),'slate':('2f3f52','5a7188',.48,0),'banana':('f2a900','ffe44a',.36,0),
 'peel':('f7dd92','fff8d6',.5,0),'brown':('43230f','7a4a22',.6,0),'violet':('4a06c0','8f1cff',.2,0),'magenta':('a80fe6','e33cff',.18,0),
 'lilac':('ff9cf6','ffe6ff',.15,0),'glowgold':('ff9a0c','ffd84a',.3,0),'foam':('d6f3fb','ffffff',.45,0),'water':('0d86d0','49d6f2',.12,0),
 'waterdk':('0757a6','1597d8',.14,0),'lime':('58b51c','c4f04a',.36,0),'glass':('9fe6ff','e6fbff',.06,0),'smoke':('0d1420','294a68',.12,0),
}
R={}
for i,k in enumerate(SW):R[k]=((i%16)*128,(i//16)*192,128,192)
R.update({
 'ball':(0,576,1024,512),'balloon':(1024,576,1024,512),
 'board':(0,1088,1024,320),'wave':(1024,1088,512,320),'chum':(1536,1088,512,192),'plate':(1536,1280,512,128),
 'eye':(0,1408,320,320),'eyemad':(320,1408,320,320),'five':(640,1408,320,320),'question':(960,1408,320,320),
 'dial':(1280,1408,384,384),'clock':(1664,1408,384,384),
 'stripes':(0,1728,320,320),'hazard':(320,1728,320,160),'lens':(320,1888,320,160),'star':(640,1728,320,320),
 'nana':(960,1728,320,320),'target':(1280,1792,256,256),'rainbow':(1536,1792,512,256),
})
