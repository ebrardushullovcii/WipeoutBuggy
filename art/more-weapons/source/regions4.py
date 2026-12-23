# Third atlas, 2048 x 2048: UFO, black hole drain, seagull swarm, crab crew. Same swatch grid as regions.py
SW = {  # name: (bottom colour, top colour, roughness, metallic)
 'cream':('e6cfa2','fff4d8',.45,0),'white':('dfe6e6','ffffff',.35,0),'navy':('0b1b30','1c3a58',.38,0),'ink':('070d18','131e30',.45,0),
 'orange':('e2560f','ffa02a',.36,0),'yellow':('f59a06','ffd63c',.34,0),'red':('b5161d','f8413a',.36,0),'coral':('e23a2c','ff7a58',.38,0),
 'teal':('04706c','17b8a6',.38,0),'mint':('3fc4ae','a6f2dc',.4,0),'aqua':('1597cf','5fe0f4',.28,0),'blue':('0f56b8','2f9af0',.32,0),
 'gold':('e08a08','ffd640',.24,.32),'brass':('9a5a12','f0b03c',.27,.85),'chrome':('6d7f8d','e6f1f4',.2,.9),'steel':('445260','8c9caa',.36,.8),
 'mouth':('2a0716','6d1230',.5,0),'tongue':('d53a55','ff8a92',.35,0),'tooth':('f3e6c4','fffdf0',.25,0),'maroon':('3a0a1c','7a1734',.45,0),
 'brown':('43230f','7a4a22',.6,0),'lime':('58b51c','c4f04a',.36,0),'glass':('9fe6ff','e6fbff',.06,0),'dust':('c78d55','eec594',.9,0),
 'alien':('2f9a34','a4ee5a',.32,0),'aliendk':('14603a','2f9a3c',.4,0),'space':('070a1e','18265a',.35,0),'swirl':('0f7fb4','6fe4ee',.2,0),
 'foam':('d6f3fb','ffffff',.45,0),'rubber':('10141c','2b3440',.7,0),'grey':('6f8494','b9cad4',.5,0),'wood':('8a4420','d58a45',.55,0),
 'walrus':('7a4634','bd8264',.5,0),'walrusdk':('4a261c','83503c',.5,0),'walruslt':('b98062','dcae8e',.5,0),'pink':('ff4f8a','ff9dbb',.4,0),
 'gull':('d9e4ea','ffffff',.5,0),'gullgrey':('6d8496','aabdca',.5,0),'beak':('ee7a08','ffc02c',.32,0),'fry':('f0a010','ffe06a',.5,0),
 'frydk':('b8700c','f0b030',.55,0),'crab':('dd4a10','ff8c34',.36,0),'crabdk':('9c2a08','e05a18',.4,0),'crablt':('ffc878','ffeac0',.42,0),
 'violet':('4a06c0','8f1cff',.2,0),'magenta':('a80fe6','e33cff',.18,0),'glowgold':('ff9a0c','ffd84a',.3,0),'ketchup':('9c0a10','e82418',.12,0),
}
R={}
for i,k in enumerate(SW):R[k]=((i%16)*128,(i//16)*192,128,192)
R.update({
 'vortex':(0,576,512,512),'fries':(512,576,512,512),'arcade':(1024,576,512,256),'coin':(1024,832,512,256),'tool':(1536,576,512,256),'cap':(1536,832,512,256),
 'checks':(0,1088,384,384),'flag':(384,1088,384,384),'shell':(768,1088,512,384),'wing':(1280,1088,768,384),
 'grin':(0,1472,512,320),'five':(512,1472,320,320),'eyemad':(832,1472,320,320),'eye':(1152,1472,320,320),'dizzy':(1472,1472,320,320),'hazard':(1792,1472,256,320),
 'dots':(0,1792,256,256),'tile':(256,1792,256,256),
})
