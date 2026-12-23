# Second atlas, 2048 x 2048: loud speakers, disco ball, harpoon chain, giant octopus. Same swatch grid as regions.py
SW = {  # name: (bottom colour, top colour, roughness, metallic)
 'cream':('e6cfa2','fff4d8',.45,0),'white':('dfe6e6','ffffff',.35,0),'navy':('0b1b30','1c3a58',.38,0),'ink':('070d18','131e30',.45,0),
 'orange':('e2560f','ffa02a',.36,0),'yellow':('f59a06','ffd63c',.34,0),'red':('b5161d','f8413a',.36,0),'coral':('e23a2c','ff7a58',.38,0),
 'teal':('04706c','17b8a6',.38,0),'mint':('3fc4ae','a6f2dc',.4,0),'aqua':('1597cf','5fe0f4',.28,0),'blue':('0f56b8','2f9af0',.32,0),
 'gold':('e08a08','ffd640',.24,.32),'brass':('9a5a12','f0b03c',.27,.85),'chrome':('6d7f8d','e6f1f4',.2,.9),'steel':('445260','8c9caa',.36,.8),
 'bassdk':('1f5a3a','3f8f4a',.35,0),'bassfin':('c9741a','f5b340',.4,0),'lip':('d8604a','ff9a7a',.38,0),'mouth':('2a0716','6d1230',.5,0),
 'tongue':('d53a55','ff8a92',.35,0),'tooth':('f3e6c4','fffdf0',.25,0),'maroon':('3a0a1c','7a1734',.45,0),'brown':('43230f','7a4a22',.6,0),
 'dogdk':('5a2510','9a4a1c',.5,0),'dog':('a2501a','d98436',.5,0),'dogtan':('d99a52','ffd79a',.5,0),'nose':('12090c','3a2228',.2,0),
 'octodk':('9c1734','d8344e',.4,0),'octo':('e0384a','ff7f68',.4,0),'sucker':('ffc9a8','fff0de',.45,0),'dillo':('c98a5a','f5c795',.5,0),
 'dillodk':('8a5230','c08450',.55,0),'afro':('2a1220','5a2a3e',.75,0),'wood':('8a4420','d58a45',.55,0),'bamboo':('a9762b','eecb70',.5,0),
 'rope':('a88149','ecd6a0',.8,0),'rubber':('10141c','2b3440',.75,0),'grey':('6f8494','b9cad4',.5,0),'pink':('ff4f8a','ff9dbb',.4,0),
 'lime':('58b51c','c4f04a',.36,0),'glowgold':('ff9a0c','ffd84a',.3,0),'eqteal':('00a89a','20e0c8',.35,0),'eqlime':('6fc81a','c0f040',.35,0),
 'eqyel':('ffa800','ffe030',.35,0),'eqcor':('f02818','ff6a40',.35,0),'glass':('9fe6ff','e6fbff',.06,0),'dust':('c78d55','eec594',.9,0),
}
R={}
for i,k in enumerate(SW):R[k]=((i%16)*128,(i//16)*192,128,192)
R.update({
 'mirror':(0,576,512,512),'floor':(512,576,512,512),'news':(1024,576,512,512),'canvas':(1536,576,512,512),
 'cone':(0,1088,384,384),'grille':(384,1088,384,384),'knob':(768,1088,384,384),'bass':(1152,1088,512,384),'plate':(1664,1088,384,384),
 'sign':(0,1472,512,320),'five':(512,1472,320,320),'eyemad':(832,1472,320,320),'eye':(1152,1472,320,320),'dizzy':(1472,1472,320,320),'grin':(1792,1472,256,320),
 'coat':(0,1792,512,256),'ospots':(512,1792,512,256),'hazard':(1024,1792,256,256),'cover':(1280,1792,256,256),'spot':(1536,1792,256,256),'towel':(1792,1792,256,256),
})
