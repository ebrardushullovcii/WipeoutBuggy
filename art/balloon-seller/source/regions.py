# One 2048 picture for the seller, his sign and his balloons. The same layout on every map, so that only the picture and the mesh change.
SW = {  # name: (coast, desert, dam) as (bottom, top), then roughness and metal
 'hair':(('a83c10','dc6826'),)*3+(.42,0),'hairlt':(('c04c16','f08038'),)*3+(.38,0),'brow':(('8a300c','b84a14'),)*3+(.55,0),
 'cloth':(('e6d2a4','fff2d2'),('3a4a72','6278a8'),('5a6e4a','8aa070'),.75,0),'cuff':(('d8c08e','f6e2b4'),('2c3a5c','4a5e8a'),('46583a','70865a'),.75,0),
 'tie':(('04807c','1cc8b8'),('e8eef0','ffffff'),('f0c21a','ffe868'),.45,0),'tiedk':(('036460','0f9c92'),('3f70c0','6fa0ea'),('1e7a3c','3cb060'),.5,0),
 'brace':(('14305c','28549a'),('14b0a8','4ee0d4'),('e03a6c','ff6a92'),.55,0),'clip':(('d07c06','ffcf38'),)*3+(.26,.35),
 'shoe':(('6e3416','b06a30'),('4a2a18','7e4c2c'),('d8b400','ffe23c'),.32,0),'shoelt':(('e8dcc0','fffaf0'),('d8c4a0','f4e6c8'),('fff0a0','fffbe0'),.35,0),'sole2':(('4a2814','6e4020'),('2a1810','4a2c1c'),('b09000','e0bc1c'),.6,0),
 'leather':(('6a3416','a45c2a'),)*3+(.55,0),'leatherin':(('2c1408','4a2612'),)*3+(.8,0),'moth':(('b8a07a','ecdcb8'),)*3+(.8,0),'mothdk':(('6a5438','8c7450'),)*3+(.8,0),
 'string':(('e4e8ea','ffffff'),)*3+(.7,0),'white':(('e8ecec','ffffff'),)*3+(.4,0),'dark':(('10141c','2b3440'),)*3+(.6,0),'wood':(('8a5426','c8904e'),)*3+(.7,0),
 'hatin':(('b08038','d8ac5c'),('b8a888','e0d4b8'),('3a7ab4','6cb0e4'),.8,0),'band':(('c81a3c','ff4664'),('14305c','28549a'),('e8ecec','ffffff'),.5,0),
 'red':(('b5161d','f8413a'),)*3+(.4,0),'collar':(('e8ecec','ffffff'),)*3+(.6,0),'sweat':(('8ad8ff','e0f8ff'),)*3+(.05,0),
}
R = {'look':(0,0,1024,1024),'keys':(1024,0,256,256)}      # his head and arms in the crowd's own layout, the near half of its picture
for i,k in enumerate(SW): R[k]=(1024+(i%8)*128,512+(i//8)*128,128,128)
R.update({'straw':(1280,0,512,256),'bandart':(1792,0,256,128),'leg':(1792,128,256,128),'sock':(1024,256,256,128),'crown':(1536,256,512,256),
 'shirt':(0,512,1024,256),'trouser':(0,1024,1024,256),'sign':(1024,1024,1024,448),'apron':(0,1792,512,256),'mothart':(1024,384,128,128)})
for i in range(8): R['bal%d'%(i+1)]=(i*256,1536,256,256)
for i in range(8): R['pop%d'%(i+1)]=(i%8*128,1280,128,128)
