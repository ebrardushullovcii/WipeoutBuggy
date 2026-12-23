import numpy as np,json,cv2
e=np.load('../../map-coast/work/elevation.npy');d=json.load(open('../../map-coast/work/layout.json'));print(e.shape,e.dtype,np.nanmin(e),np.nanmax(e))
if e.ndim==3:print(e[0,0],e[-1,-1])
np.save('e.npy',e)
json.dump({'lines':[[[round(p[0],1),round(p[1],1)] for p in l[::12]]+[[round(l[-1][0],1),round(l[-1][1],1)]] for l in d['lines']],'plots':[[p[0],p[1],p[2]] for p in d['plots']],'loot':[[p[1],p[2]] for p in d['loot']],'gate':d['gate']},open('map.json','w'))
