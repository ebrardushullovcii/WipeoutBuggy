# One 2048 picture per map, all with this layout. The swatches are 128 pixels, everything else has its own rectangle.
SW = {  # name: (bottom colour, top colour, roughness, metallic)   the crowd's own swatches first
 'blush':('c98f5c','e8b884',.45,0),'brow':('3a1c10','5a2c18',.6,0),'lash':('1a0a12','2a1018',.5,0),'white':('f2efe4','ffffff',.18,0),
 'trim':('f59a06','ffd63c',.4,0),'trim2':('e8e0cc','fff8e6',.5,0),'sole':('18283c','2a3f58',.6,0),'strap':('f59a06','ffd63c',.4,0),
 'sick':('8fb65a','a9cc74',.45,0),'sickdk':('6f9a44','8ab45c',.45,0),'skin':('eeb48c','fbcfa8',.45,0),'ink':('070d18','131e30',.45,0),
 'pad':('f59a06','ffd63c',.3,0),'paddk':('c46a04','ee9a14',.4,0),'elastic':('0f8f8c','23c0b0',.6,0),'flagred':('c4141c','f0342c',.5,0),
 'cap':('0a7f80','1cc0b4',.2,0),'capdk':('065a5c','0f8f8c',.25,0),'capwhite':('dfe8ea','ffffff',.2,0),'steel':('8494a2','e2ecf2',.22,.75),
 'rubber':('14181e','2a3038',.75,0),'rubberdk':('0a0d12','14181e',.85,0),'rubberlt':('262c34','3c444e',.65,0),'paintwhite':('e4e6e0','ffffff',.4,0),
 'coral':('e23a2c','ff7a58',.5,0),'pink':('e0407a','ff86ac',.5,0),'rope':('c89a5a','f4dcae',.85,0),'wood':('8a4e22','c8844a',.7,0),
 'woodlt':('b07c46','dcae74',.75,0),'wooddk':('4e2a12','7a4420',.75,0),'iron':('2c3440','566474',.4,.6),'metal':('b8c6d0','eef6fa',.25,.55),
 'metaldk':('5e6e7c','8c9caa',.35,.5),'foam':('dceef6','ffffff',.5,0),'foamblue':('aadcf0','dcf4ff',.4,0),'sockA':('e0407a','ff7aa8',.85,0),
 'sockB':('f4f0e4','ffffff',.85,0),'yellow':('f59a06','ffd63c',.35,0),'mouth':('2a0716','6d1230',.5,0),'cheek':('8cb658','b4d888',.45,0),
}
R = {k: (1024 + 128 * (i % 8), 384 + 128 * (i // 8), 128, 128) for i, k in enumerate(SW)}
R.update({
 'face': (0, 0, 1024, 512), 'flagA': (1024, 0, 512, 384), 'flagB': (1536, 0, 512, 384),
 'torso': (0, 512, 512, 256), 'shorts': (512, 512, 512, 256), 'arm': (0, 768, 256, 256), 'leg': (256, 768, 256, 256), 'eye': (512, 768, 256, 256), 'dizzy': (768, 768, 256, 256),
 'side': (0, 1024, 2048, 192), 'tread': (0, 1216, 2048, 256), 'inner': (0, 1472, 2048, 128),
 'plate': (0, 1600, 448, 448), 'cappic': (448, 1600, 512, 256), 'bib': (960, 1600, 256, 256), 'back': (1216, 1600, 448, 448),
})
