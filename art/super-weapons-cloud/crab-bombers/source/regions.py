# Atlas layout of the crab bombers, 4096 x 4096, origin top left. name: (x, y, w, h)
import importlib.util,os
_H=os.path.dirname(os.path.abspath(__file__));ART=os.path.abspath(os.path.join(_H,'..','..','..'))
_s=importlib.util.spec_from_file_location('super_regions',os.path.join(ART,'super-weapons','source','regions.py'));_m=importlib.util.module_from_spec(_s);_s.loader.exec_module(_m)
SW=dict(_m.SW)      # the paint swatches of the other super weapons, plus what gulls and crabs need. name: (bottom, top, roughness, metallic)
SW.update({'gull':('dfe8ec','ffffff',.5,0),'gullgrey':('6d8496','a6b8c8',.5,0),'gulldk':('22384c','3f5a72',.5,0),'beak':('ee7208','ffc02c',.3,0),'beakdk':('b8480a','ea8214',.34,0),
 'fry':('f0a010','ffe06a',.5,0),'frydk':('b8700c','f0b030',.55,0),'ketchup':('9c0a10','e82418',.12,0),'crab':('dd4a10','ff8c34',.34,0),'crabdk':('9c2a08','e05a18',.38,0),'crablt':('ffc878','ffeac0',.42,0),
 'leather':('5a2c14','9c5a2c',.5,0),'leatherdk':('32170a','5c3016',.55,0),'glowpurple':('a80fe6','e88cff',.2,0),'violet':('4a06c0','8f1cff',.2,0),'asphalt':('2a323c','4a5560',.85,0),'glassteal':('0c5a66','3fc4d0',.08,0)})
R={}
for i,k in enumerate(SW):R[k]=((i%16)*128,(i//16)*192,128,192)
assert len(SW)<=96
R.update({
 'muscle':(0,768,1024,192),'honk':(1024,768,1024,192),'there':(0,960,1024,192),'heavy':(1024,960,1024,192),      # plates of the big karts
 'eye':(2048,0,512,512),'five':(2560,0,512,512),'roundel':(3072,0,512,512),'go':(3584,0,512,512),
 'frybywire':(2048,512,1024,256),'tips':(3072,512,512,256),'wait':(3584,512,512,512),'pitcrew':(2048,768,1024,256),'splash':(3072,768,512,256),
 'feathers':(0,1152,2048,896),'shell':(2048,1024,2048,1024),
 'wingtop':(0,2048,2048,1024),'wingbot':(2048,2048,2048,1024),
 'carton':(0,3072,1024,768),'tower':(1024,3072,768,768),'checks':(1792,3072,512,512),'flag':(2304,3072,384,384),'mouthopen':(2688,3072,640,512),'grin':(3328,3072,768,384),
 'tread':(2304,3456,384,384),'runway':(0,3840,1024,256),'pitring':(1024,3840,1024,256),'pitstop':(2048,3840,1024,256),'hazard':(1792,3584,512,256),'wheel':(3584,3456,512,512),'deck':(2688,3584,896,256),'sock':(3072,3840,512,256)})
