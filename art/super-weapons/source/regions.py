# Shared atlas layout for the super weapons, 4096 x 4096, origin top left. name: (x, y, w, h)
import importlib.util, os
# paint swatches: same colours as the first six weapons, plus a few. name: (bottom, top, roughness, metallic)
SW={'cream':('e6cfa2','fff4d8',.45,0),'white':('dfe6e6','ffffff',.35,0),'navy':('0b1b30','1c3a58',.38,0),'ink':('070d18','131e30',.45,0),
 'orange':('e2560f','ffa02a',.36,0),'yellow':('f59a06','ffd63c',.34,0),'red':('b5161d','f8413a',.36,0),'coral':('e23a2c','ff7a58',.38,0),
 'teal':('04706c','17b8a6',.38,0),'mint':('3fc4ae','a6f2dc',.4,0),'aqua':('1597cf','5fe0f4',.28,0),'blue':('0f56b8','2f9af0',.32,0),
 'gold':('e08a08','ffd640',.24,.32),'brass':('9a5a12','f0b03c',.27,.85),'chrome':('6d7f8d','e6f1f4',.2,.9),'steel':('445260','8c9caa',.36,.8),
 'vyellow':('ffc21c','ffc21c',.2,0),'vcoral':('f8413a','f8413a',.2,0),'vcream':('fff4d8','fff4d8',.2,0),'vteal':('12a99b','12a99b',.2,0),'vblue':('2f8cf0','2f8cf0',.2,0),
 'mouth':('2a0716','6d1230',.5,0),'mouthdk':('1c0410','4a0a22',.6,0),'tongue':('d53a55','ff8a92',.3,0),'tooth':('f3e6c4','fffdf0',.22,0),'gum':('a51e46','ff6f86',.32,0),
 'rubber':('10141c','2b3440',.7,0),'rope':('a88149','ecd6a0',.8,0),'foam':('d6f3fb','ffffff',.45,0),'water':('0d86d0','49d6f2',.12,0),'waterdk':('0757a6','1597d8',.14,0),
 'glowgold':('ff9a0c','ffd84a',.3,0),'glowwhite':('fff0c0','fffbe8',.3,0),'glowred':('ff3a1c','ff7a4a',.3,0),'whale':('2356c4','3f78e8',.33,0),'whaledk':('163a94','2a5cc8',.36,0),
 'sick':('5f9a3a','a9d66a',.36,0),'sickdk':('2f6a35','5a9a48',.38,0),'sickbelly':('dbe59a','f6fbd0',.4,0),'suds':('ffd9ea','ffffff',.3,0),'soap':('8fdcf5','e9fbff',.2,0),'ember':('ff5a00','ffb400',.35,0),
 'belly':('d9e4e8','fffaf0',.4,0),'lime':('58b51c','c4f04a',.36,0),'grey':('6f8494','b9cad4',.5,0),'wood':('8a4420','d58a45',.55,0),'pink':('e0527a','ff9cb4',.3,0)}
R={}
for i,k in enumerate(SW):R[k]=((i%16)*128,(i//16)*192,128,192)
R.update({
 # Pinball
 'eye':(2048,0,512,512),'five':(2560,0,512,512),'star':(3072,0,512,512),'table':(3584,0,512,768),
 'digits':(2048,512,1536,192),'ball':(0,1024,2048,1024),'board':(2048,1024,2048,640),'sign':(2048,1664,1024,256),
 # the four of the second round
 'dotred':(0,768,512,256),'dotmint':(512,768,512,256),'sharkprint':(1024,768,512,256),'holdon':(1536,768,512,128),'clean':(1536,896,512,128),
 'chomp':(3072,1664,640,384),
})
# The atlases of the first ten weapons sit in the lower half, so borrowed parts keep their paint. An own name wins, then more-weapons, then weapons-and-items
def _load(folder):
 sp=importlib.util.spec_from_file_location('r_'+folder.replace('-','_'),os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..',folder,'source','regions.py'));m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m.R
for _f,_x in(('more-weapons',0),('weapons-and-items',2048)):
 for _k,(_a,_b,_w,_h) in _load(_f).items():R.setdefault(_k,(_a+_x,_b+2048,_w,_h))
