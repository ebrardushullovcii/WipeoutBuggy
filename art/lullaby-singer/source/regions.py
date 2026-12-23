# Where everything sits on the 2048 picture, in pixels from the top left. The same for all three looks.
# colours per look: coast, desert, dam. One entry = the same everywhere. (bottom, top, roughness, metallic)
SW = {
 'blush':(('9c4a2c','c8643c'),.45,0),'trimA':(('f2b91c','ffdf5a'),('0a6f6c','19a89a'),('e8d8b8','fff6e0'),.55,0),'trimB':(('e6cfa2','fff4d8'),.6,0),'cord':(('e6eef0','ffffff'),.6,0),
 'satin':(('0a1730','1f3f74'),('dfe6ea','ffffff'),('e9dcc4','fffaf0'),.28,0),'lining':(('8a1f4a','d0447a'),('0a6f6c','19a89a'),('b04a72','e07a9c'),.5,0),'bow':(('c21a56','ff5a94'),('0b1b30','2a4a70'),('4aa6c8','9ce0f4'),.35,0),'gold':(('d07c06','ffd64a'),.25,.4),
 'wood':(('9a4a16','e89a48'),.4,0),'wooddk':(('3a1a10','6a3420'),.45,0),'steel':(('8494a2','eaf4fa'),.22,.7),'rod':(('0a7f80','2ad0c0'),.3,0),
 'cork':(('a8743c','e0b070'),.85,0),'line':(('dfe8ee','ffffff'),.4,0),'white':(('dfe6e6','ffffff'),.35,0),'tear':(('4ab8f0','d4f6ff'),.05,0),
 'brow':(('06070e','1c1a2c'),.5,0),'lid':(('8e4626','b8653a'),.45,0),'mouth':(('2a0716','6d1230'),.4,0),'star':(('ffb81c','ffe45a'),.4,0),
 'foam':(('cfe4ee','ffffff'),.6,0),'hairdk':(('070a18','18244a'),.3,0),'curlA':(('d8447c','ff8ab4'),.45,0),'curlB':(('2a90c8','7cd4f8'),.45,0),
}
R = {'face':(0,0,1024,512),'seq':(1024,0,1024,512),'bottom':(0,512,512,256),'torso':(512,512,512,256),'skin':(1024,512,256,256),'hair':(1280,512,256,256),'moon':(1536,512,512,512)}
for i,k in enumerate(SW): R[k]=((i%12)*128,768+(i//12)*128,128,128)
R.update({'uke':(0,1024,512,256),'hatband':(512,1024,256,128),'fluff':(768,1024,256,256)})
GLOW=(1536,512,512,512)      # the moon. Only this part of the picture may shine by itself
MOONFACE=(130,262)     # middle of the face in the moon's part of the picture
# The nightcap and the ZZZ have a small picture of their own, 1024 px. These numbers count as if it were 2048
SLEEP={'sock':(0,0,1024,1024),'fluff':(1024,0,512,512),'bobble':(1536,0,512,512),'tag':(0,1024,512,896),'zface':(512,1024,256,256),'zside':(768,1024,256,256),'inside':(512,1280,128,128),'cord':(640,1280,128,128)}
