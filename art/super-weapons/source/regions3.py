# Third shared atlas, 4096 x 4096, for Ghost army, Storm grid and Slip and slide. Top left: own paint. Top right: the last four weapons. Bottom left: frost exhaust and laser headlights
import importlib.util, os
_H=os.path.dirname(os.path.abspath(__file__))
def _mod(p,n):
 sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m);return m
SW=dict(_mod(os.path.join(_H,'regions.py'),'super_regions').SW)
SW.update({'hotpink':('ff2f86','ff7fb4',.3,0),'glowpink':('ff4fa0','ffb0d6',.3,0),'glowteal':('12d8c4','a8fff2',.3,0),'glowlime':('8fe02a','e6ff8a',.3,0),'glowcor':('ff4a30','ffa27e',.3,0),
 'storm':('4a5878','8b9cba',.8,0),'stormdk':('27324e','4a5a7c',.8,0),'stormlt':('b9c6da','f2f7ff',.8,0),'coffee':('3a1c0e','6b3a1e',.25,0),'cloth':('d8d4cc','ffffff',.85,0),'tears':('2fa8ee','bdeaff',.12,0),'iceblue':('7cc8ee','e6f8ff',.12,0)})
R={}
for i,k in enumerate(SW):R[k]=((i%16)*128,(i//16)*192,128,192)
R.update({'bl1':(0,768,512,512),'bl2':(512,768,512,512),'bl3':(1024,768,512,512),'bl4':(1536,768,512,512),'bl5':(0,1280,512,512),'bl6':(512,1280,512,512),'cloud':(1024,1280,512,512),'ice':(1536,1280,512,512),
 'hoo':(0,1792,512,256),'shh':(512,1792,256,256),'lidwood':(768,1792,512,256),'c13':(1280,1792,128,128),'c10':(1408,1792,128,128),'c99':(1536,1792,128,128),'c666':(1664,1792,128,128),'cold':(1280,1920,256,128),'grr':(1536,1920,256,128),'c1':(1792,1792,128,128)})
QUAD={('last-weapons','regions.py'):(2048,0),('more-weapons','regions5.py'):(0,2048)}
for (_p,_f),(_x,_y) in QUAD.items():
 for _k,(_a,_b,_w,_h) in _mod(os.path.join(_H,'..','..',_p,'source',_f),'pw_'+_p[:4]).R.items():R.setdefault(_k,(_a+_x,_b+_y,_w,_h))
