# Fourth atlas, 2048 x 2048: inflatable flamingo, saw wheels, frost exhaust, laser headlights. Same swatch grid as regions.py
SW = {  # name: (bottom colour, top colour, roughness, metallic)
 'cream':('e6cfa2','fff4d8',.45,0),'white':('dfe6e6','ffffff',.35,0),'navy':('0b1b30','1c3a58',.38,0),'ink':('070d18','131e30',.45,0),
 'orange':('e2560f','ffa02a',.36,0),'yellow':('f59a06','ffd63c',.24,0),'red':('b5161d','f8413a',.36,0),'coral':('e23a2c','ff7a58',.38,0),
 'teal':('04706c','17b8a6',.38,0),'mint':('3fc4ae','a6f2dc',.4,0),'aqua':('1597cf','5fe0f4',.28,0),'blue':('0f56b8','2f9af0',.32,0),
 'gold':('e08a08','ffd640',.24,.32),'brass':('9a5a12','f0b03c',.27,.85),'chrome':('6d7f8d','e6f1f4',.2,.9),'steel':('445260','8c9caa',.36,.8),
 'mouth':('2a0716','6d1230',.5,0),'tongue':('d53a55','ff8a92',.35,0),'tooth':('f3e6c4','fffdf0',.25,0),'maroon':('3a0a1c','7a1734',.45,0),
 'brown':('43230f','7a4a22',.6,0),'lime':('58b51c','c4f04a',.36,0),'glass':('9fe6ff','e6fbff',.06,0),'dust':('c78d55','eec594',.9,0),
 'pink':('f0337c','ff7fb0',.16,0),'pinkdk':('c01258','f0407f',.18,0),'pinklt':('ff8fbb','ffd0e2',.18,0),'fish':('2c7f93','62c3c9',.3,0),
 'fishdk':('134454','2c7387',.34,0),'fishlt':('c9ecdf','f4fff6',.36,0),'blade':('b9c8d2','f8fdff',.14,.75),'snow':('cfe4f2','ffffff',.6,0),
 'snowdk':('93bcd8','d3e9f6',.6,0),'ice':('58bfe8','d2f6ff',.08,0),'icedk':('1f7fc4','74cdf2',.1,0),'carrot':('e0560a','ff9a30',.42,0),
 'fever':('ff5a68','ffa0a0',.55,0),'coal':('14161c','30343e',.8,0),'ant':('5a1410','a83424',.24,0),'antdk':('2c0a0c','5c1814',.28,0),
 'antlt':('c85a3a','ec9268',.3,0),'laser':('ff1f3a','ff6a4a',.2,0),'lasercore':('fff0a0','fffff0',.2,0),'glowgold':('ff9a0c','ffd84a',.3,0),
 'scorch':('17100e','3c2a22',.95,0),'wood':('8a4420','d58a45',.55,0),'rubber':('10141c','2b3440',.7,0),'grey':('6f8494','b9cad4',.5,0),
}
R={}
for i,k in enumerate(SW):R[k]=((i%16)*128,(i//16)*192,128,192)
R.update({
 'cantswim':(0,576,512,256),'achoo':(512,576,512,256),'remember':(1024,576,512,256),'knit':(1536,576,512,256),
 'fishskin':(0,832,512,384),'feather':(512,832,512,384),'burn':(1024,832,384,384),'germ':(1408,832,320,320),'flake':(1728,832,320,320),
 'five':(0,1216,320,320),'eyemad':(320,1216,320,320),'eye':(640,1216,320,320),'dizzy':(960,1216,320,320),'sick':(1280,1216,320,320),'lens':(1600,1216,320,320),
 'grin':(0,1536,512,320),'hazard':(512,1536,256,320),'board':(768,1536,512,320),'plaster':(1280,1536,320,160),
})
