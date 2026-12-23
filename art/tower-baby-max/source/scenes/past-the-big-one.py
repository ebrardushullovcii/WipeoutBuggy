# The baby cheers on the rear wing on the way past the big Max
# PLACE 1 230
import importlib.util,json
W=weapon('roof-tower');surfers([('Surfer_Aww',f) for f in(6,13,42)],big=())
p,d,n=road(PL[0],PL[1]);bp=p+d*3.0-n*.6;s_=spot(SPOTS_['BabySeat'][0])
BM=buggy(bp,yaw(-d)+8,0,-1,[(old_seat(W,1,None,'Baby_Fire',6),s_),(new_baby('Max','Baby_Fire',6),s_)])
cam=on(p+d*9.3+n*1.7,3.5);A_=on(p-d*46+n*2.5);big=ART+'/speaker-tower';q_=importlib.util.spec_from_file_location('big_tiers',big+'/source/tiers.py');big_tiers=importlib.util.module_from_spec(q_);q_.loader.exec_module(big_tiers)
info=json.load(open(big+'/parts.json'))['parts'];show=[k for k in big_tiers.visible(0,0) if not info[k].get('starts_hidden') and (not k.startswith('MV_Sheet_') or k.endswith('Nobody'))]
tower(big+'/speaker-tower.blend',Matrix.Translation(A_)@T(r=(0,0,yaw(bp-A_))),lambda k:k in show)
crowd(p-d*7,-d,26,7,12,keep=lambda k:(k-A_).xy.length>7,look=tuple(p),bigs=0)
camera(cam,on(p+d*1.4-n*.55,3.35),25);render()
