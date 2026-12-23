# One atlas for all three weapons, 2048 x 2048: popcorn cannon, squirt gun, flip-flop launcher. The swatches are those of last-weapons.
SW = {  # name: (bottom colour, top colour, roughness, metallic)
 'cream':('e6cfa2','fff4d8',.45,0),'white':('dfe6e6','ffffff',.35,0),'navy':('0b1b30','1c3a58',.38,0),'ink':('070d18','131e30',.45,0),
 'orange':('e2560f','ffa02a',.36,0),'yellow':('f59a06','ffd63c',.24,0),'red':('b5161d','f8413a',.36,0),'coral':('e23a2c','ff7a58',.38,0),
 'teal':('04706c','17b8a6',.38,0),'mint':('3fc4ae','a6f2dc',.4,0),'aqua':('1597cf','5fe0f4',.28,0),'blue':('0f56b8','2f9af0',.32,0),
 'gold':('e08a08','ffd640',.24,.32),'brass':('9a5a12','f0b03c',.27,.85),'chrome':('6d7f8d','e6f1f4',.2,.9),'steel':('445260','8c9caa',.36,.8),
 'mouth':('2a0716','6d1230',.5,0),'tongue':('d53a55','ff8a92',.35,0),'tooth':('f3e6c4','fffdf0',.25,0),'brown':('43230f','7a4a22',.6,0),
 'wood':('5a2810','a85c2c',.5,0),'wooddk':('34160c','6a3418',.5,0),'rubber':('10141c','2b3440',.7,0),'grey':('6f8494','b9cad4',.5,0),
 'vamp':('9fc6b4','dcf2e2',.5,0),'vampdk':('6fa08e','a4cdb8',.5,0),'hair':('0a0c18','2a2f4a',.22,0),'lotion':('eee6d2','ffffff',.12,0),
 'lotiondk':('cfc6b4','f2ecdf',.16,0),'fur':('41618a','86aed2',.75,0),'furdk':('28436a','557ba8',.75,0),'furlt':('c9dcec','f8fcff',.75,0),
 'nose':('d8405c','ff8f9c',.3,0),'pink':('f0337c','ff7fb0',.16,0),'ball1':('d81f2c','ff5a48',.10,0),'ball2':('f59a06','ffe04a',.10,0),
 'ball3':('058a80','2ce0c4',.10,0),'ball4':('e02a78','ff8cc0',.10,0),'bolt':('fff3a0','ffffff',.2,0),'halo':('1a6cff','4fd8ff',.2,0),
 'ghost':('bcd8ea','ffffff',.7,0),'ghostdk':('8fb2cc','cfe4f2',.7,0),'glow':('ff9a0c','fff08a',.3,0),'bone':('f2ead0','ffffff',.4,0),
 'xblack':('05070f','0c1024',.6,0),'copper':('8a3a18','e07a44',.28,.8),'violet':('3a1f9a','7a5cf0',.36,0),'glass':('9fe6ff','e6fbff',.06,0),
 'lime':('4f9a14','b4e83a',.6,0),'joey':('b0561c','f09a4c',.6,0),'ply':('0f86a0','36c4c8',.6,0),'plydk':('0c4f9e','2f8ae0',.6,0),
}
R={}
for i,k in enumerate(SW):R[k]=((i%16)*128,(i//16)*192,128,192)
for i,k in enumerate(('lime','joey','ply','plydk')):R[k]=(1920,576+192*i,128,192)   # the free column on the right
R.update({
 'popcorn':(0,576,512,256),'showing':(512,576,512,256),'stripesv':(1024,576,256,256),'squirt':(1280,576,384,256),'film':(1664,576,256,256),
 'eye':(0,832,320,320),'eyered':(320,832,320,320),'eyecat':(640,832,320,320),'eyevio':(960,832,320,320),'eyeblue':(1280,832,320,320),'scales':(1600,832,320,320),
 'sole1':(0,1152,256,320),'sole2':(256,1152,256,320),'sole3':(512,1152,256,320),'sole4':(768,1152,256,320),'swirl':(1280,1152,320,320),'propeller':(1600,1152,320,320),
 'shoebox':(0,1472,512,320),'sun':(512,1472,320,320),'stripes':(832,1472,256,320),'hazard':(1536,1792,256,256),
})
# The atlas of the two merges is the same picture with these painted over things they don't use
M=dict(R,**{'film1':(0,1792,512,256),'film2':(512,1792,512,256),'film3':(1024,1792,512,256),'film4':(1088,1472,512,256),'film5':(320,832,512,256),'film6':(512,1472,512,256),
 'drivein':(1280,1152,512,256),'brigade':(1600,1472,320,256)})
