# Shared atlas layout, 2048 x 2048, origin top left. name: (x, y, w, h). Same swatch grid and colours as weapons-and-items.
SW = {  # name: (bottom colour, top colour, roughness, metallic)
 'cream':('e6cfa2','fff4d8',.45,0),'white':('dfe6e6','ffffff',.35,0),'navy':('0b1b30','1c3a58',.38,0),'ink':('070d18','131e30',.45,0),
 'orange':('e2560f','ffa02a',.36,0),'yellow':('f59a06','ffd63c',.34,0),'red':('b5161d','f8413a',.36,0),'coral':('e23a2c','ff7a58',.38,0),
 'teal':('04706c','17b8a6',.38,0),'mint':('3fc4ae','a6f2dc',.4,0),'aqua':('1597cf','5fe0f4',.28,0),'blue':('0f56b8','2f9af0',.32,0),
 'gold':('e08a08','ffd640',.24,.32),'brass':('9a5a12','f0b03c',.27,.85),'chrome':('6d7f8d','e6f1f4',.2,.9),'steel':('445260','8c9caa',.36,.8),
 'pink':('ff5f8f','ffb3c4',.42,0),'pinkdk':('c22458','f2527f',.42,0),'pinklt':('ffb9c6','fff0ee',.42,0),'maroon':('3a0a1c','7a1734',.45,0),
 'mouth':('2a0716','6d1230',.5,0),'tongue':('d53a55','ff8a92',.35,0),'tooth':('f3e6c4','fffdf0',.25,0),'dino':('2f9a3c','8fdc4a',.42,0),
 'dinodk':('14603a','2f9a4c',.45,0),'dinolt':('d9e88a','fbffcf',.45,0),'hivis':('ff5a0a','ff9a2a',.42,0),'reflect':('b9c4c8','ffffff',.22,.3),
 'rock':('3a2c33','75606a',.8,0),'rockdk':('1d151b','43343c',.85,0),'wood':('8a4420','d58a45',.55,0),'bamboo':('a9762b','eecb70',.5,0),
 'rope':('a88149','ecd6a0',.8,0),'rubber':('10141c','2b3440',.75,0),'grey':('6f8494','b9cad4',.5,0),'dust':('c78d55','eec594',.9,0),
 'sauce':('8f0d0d','e8301a',.14,0),'pufferlt':('ffe9b0','fffbe6',.4,0),'puffer':('f28a12','ffd04a',.38,0),'brown':('43230f','7a4a22',.6,0),
 'flame':('d81000','ff5200',.4,0),'flamelt':('ff8400','ffd000',.4,0),'bflame':('0024c8','0078ff',.4,0),'glowgold':('ff9a0c','ffd84a',.3,0),
 'foam':('ffdfe6','ffffff',.45,0),'lime':('58b51c','c4f04a',.36,0),'glass':('9fe6ff','e6fbff',.06,0),'bflamelt':('28b4ff','b4f2ff',.4,0),
}
R={}
for i,k in enumerate(SW):R[k]=((i%16)*128,(i//16)*192,128,192)
R.update({
 'hearts':(0,576,512,512),'shirt':(512,576,512,512),'lava':(1024,576,512,512),'spots':(1536,576,512,512),
 'drum':(0,1088,384,384),'knob':(384,1088,384,384),'label':(768,1088,512,384),'sticker':(1280,1088,384,384),'gauge':(1664,1088,384,384),
 'grin':(0,1472,512,320),'five':(512,1472,320,320),'eyemad':(832,1472,320,320),'eye':(1152,1472,320,320),'dizzy':(1472,1472,320,320),'vest':(1792,1472,256,320),
 'sock':(0,1792,256,256),'checks':(256,1792,256,256),'film':(512,1792,256,256),'fgrin':(768,1792,512,256),'scales':(1280,1792,512,256),'hazard':(1792,1792,256,256),
})
