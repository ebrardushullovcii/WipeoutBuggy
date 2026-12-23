# Second shared atlas, 4096 x 4096, for the super weapons from Kraken on. Top left: own paint. Top right and bottom left: the atlases of the parents, so borrowed parts keep their paint
import importlib.util, os
_H=os.path.dirname(os.path.abspath(__file__))
def _mod(p,n):
 sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
SW=dict(_mod(os.path.join(_H,'regions.py'),'super_regions').SW);SW.update({'hotpink':('ff2f86','ff7fb4',.3,0),'glowpink':('ff4fa0','ffb0d6',.3,0),'glowteal':('12d8c4','a8fff2',.3,0),'glowlime':('8fe02a','e6ff8a',.3,0),'glowcor':('ff4a30','ffa27e',.3,0)})
R={}
for i,k in enumerate(SW):R[k]=((i%16)*128,(i//16)*192,128,192)
R.update({'coat2':(0,768,1024,512),'spots2':(1024,768,1024,512),'scales2':(0,1280,1024,512),'goldmirror':(1024,1280,512,512),'news2':(1536,1280,512,512),
 'walkies':(0,1792,512,128),'dropit':(512,1792,512,128),'record':(1024,1792,256,256),'face05':(1280,1792,256,256),'tile0':(0,1920,128,128),'tile1':(128,1920,128,128),'tile2':(256,1920,128,128),'tile3':(384,1920,128,128),'tile4':(512,1920,128,128)})
QUAD={'regions3.py':(2048,0),'regions4.py':(0,2048)}
for _f,(_x,_y) in QUAD.items():
 for _k,(_a,_b,_w,_h) in _mod(os.path.join(_H,'..','..','more-weapons','source',_f),'mw_'+_f[:-3]).R.items():R.setdefault(_k,(_a+_x,_b+_y,_w,_h))
