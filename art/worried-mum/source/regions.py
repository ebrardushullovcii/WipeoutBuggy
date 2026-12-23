# One 2048 picture for the mum, for what she carries and for the gear. The same layout on every map, so that only the picture and the mesh change.
SW = {  # name: (coast, desert, dam) as (bottom, top), then roughness and metal
 'hat':(('ffbe00','ffdc20'),('3fb8bc','86e6e0'),('4aa2ea','92d0ff'),.72,0),'hatdk':(('e89c00','ffc010'),('2c9ca4','5accc8'),('3084d0','66b4f2'),.78,0),'rim':(('e8ecec','ffffff'),)*3+(.55,0),
 'band':(('c01436','ee3450'),('12264c','27467e'),('c01c50','f0487a'),.6,0),'suit':(('c01436','ee3450'),('12264c','27467e'),('d02c60','ff6a92'),.6,0),'trim':(('e8ecec','ffffff'),)*3+(.5,0),
 'hair':(('5a2412','9a4a22'),)*3+(.42,0),'hairlt':(('8a3e1a','c46a34'),)*3+(.38,0),'brow':(('3a160c','5a2614'),)*3+(.55,0),
 'gold':(('d07c06','ffcf38'),)*3+(.26,.35),'steel':(('8494a2','e2ecf2'),)*3+(.22,.75),'dark':(('2a3542','5a6a7a'),)*3+(.4,.5),'black':(('10141c','2b3440'),)*3+(.6,0),
 'neon':(('d2dc06','f8ff3c'),)*3+(.3,0),'neondk':(('a4b400','dcea14'),)*3+(.35,0),'navy':(('0b1b30','1c3a58'),)*3+(.4,0),
 'rope':(('d8b070','f8e2b8'),('d8b070','f8e2b8'),('eef2f4','ffffff'),.8,0),'bagin':(('0a5c60','128088'),('0c1c38','1a3258'),('10305a','1c4a80'),.9,0),'towel':(('e8ecec','ffffff'),)*3+(.95,0),'tissue':(('dfe8f0','ffffff'),)*3+(.9,0),
 'glass':(('bfe6f4','eefaff'),)*3+(.06,0),'slipper':(('f0a8b4','ffd0d8'),('3fb8bc','86e6e0'),('e8ecec','ffffff'),.85,0),'sole2':(('c01436','ee3450'),('12264c','27467e'),('4aa2ea','92d0ff'),.6,0),'lotion':(('ffb400','ffd83c'),)*3+(.3,0),
 'lid':(('2f9aa0','6fd0cc'),('2f9aa0','6fd0cc'),('4a90d8','8ac4f4'),.45,0),'cap':(('e4f0f4','ffffff'),)*3+(.25,0),'coat':(('d02c60','ff6a92'),)*3+(.35,0),'button':(('e8ecec','ffffff'),)*3+(.3,0),'red':(('b5161d','f8413a'),)*3+(.4,0),
}
R = {'look':(0,0,1024,1024),'keys':(1024,0,256,256)}      # her body in the crowd's own layout, the near half of its picture
for i,k in enumerate(SW): R[k]=(1024+(i%8)*128,256+(i//8)*128,128,128)
R.update({'brim':(0,1024,1024,384),'bagA':(1024,768,1024,640),'skirt':(0,1408,1024,256),'towelart':(1024,1408,512,256),'label':(1536,1408,256,384),'sleeve':(1280,0,256,256),'lenslight':(1536,0,128,128),'tartan':(1792,1408,256,384),'coatart':(0,1664,1024,384),'thumbs':(1024,1664,512,128)})
