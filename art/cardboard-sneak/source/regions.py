# One 2048 picture for the sneak and his cardboard. The same layout on every map, so that only the picture and the mesh change.
SW = {  # name: (coast, desert, dam) as (bottom, top), then roughness and metal
 'hair':(('3a2415','6b4526'),)*3+(.58,0),'hairlt':(('54351d','8c5f36'),)*3+(.55,0),'brow':(('24150c','3d2616'),)*3+(.55,0),
 'card':(('b98650','d3a36b'),)*3+(.9,0),'wood':(('b98a4c','e6c184'),)*3+(.6,0),'tape':(('8f9ba4','c9d2d8'),)*3+(.32,.15),'rope':(('b98f55','ecd2a0'),)*3+(.85,0),
 'leaf':(('1f8a34','5fd04a'),('6f7f3c','a9b45a'),('1e6a3a','4aa04e')),'leaf2':(('2fa53c','8be35c'),('8c8a48','c6bf72'),('c79a18','f4d548')),
 'twig':(('5a3a20','8c6238'),)*3+(.7,0),'rock':(('6d7680','aab4bd'),)*3+(.85,0),'paint':(('2c9c3c','4cc850'),('808a94','aab4bc'),('1f6f3c','3c9a4c'),.6,0),
 'band':(('e9445c','ff6a7c'),('3fa7b8','74d2dc'),('4a86d8','7ab2f2'),.6,0),'white':(('e4eaf0','ffffff'),)*3+(.5,0),'dark':(('1b1412','33261f'),)*3+(.8,0),
}
for k_ in('leaf','leaf2'):SW[k_]=SW[k_]+(.55,0)
R = {'look':(0,0,1024,1024),'keys':(1024,0,256,256)}      # his body in the crowd's own layout
for i,k in enumerate(SW): R[k]=(1024+(i%8)*128,256+(i//8)*128,128,128)
R.update({'sign':(1024,768,512,256),'edge':(1536,768,512,64),'scarf':(1536,832,512,96),'front':(0,1024,1024,1024),'back':(1024,1024,1024,1024)})
