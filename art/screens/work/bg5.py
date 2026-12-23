# Paints the lightning tower and its bolts out of the building still, for the 5-wave version. Run from screens/. Needs numpy and opencv.
import cv2,numpy as np
im=cv2.imread('img/bg/build-clean.jpg');o=im.copy();H,W=im.shape[:2]
def clone(poly,dx,dy,feather=5):
    global o
    M=np.zeros((H,W),np.uint8);cv2.fillPoly(M,[np.array(poly)],255)
    s=np.roll(im,(-dy,-dx),(0,1));a=cv2.GaussianBlur(M,(0,0),feather)[...,None]/255.
    o=(o*(1-a)+s*a).astype(np.uint8)
# the tower: upper part from the slope on its left, foot from the grass in front of the next square
clone([(1140,372),(1140,296),(1250,296),(1262,372)],-112,2)
clone([(1136,366),(1262,366),(1262,420),(1136,420)],-100,8)
clone([(1130,414),(1268,414),(1262,470),(1244,520),(1140,520),(1126,470)],232,-4)
# the bolts: thin bright violet lines over the crowd
h=cv2.cvtColor(o,cv2.COLOR_BGR2HSV);b,g,r=[o[...,i].astype(int) for i in range(3)]
m=((b>g+8)&(b>150)&(r>g-12)&(b>r)).astype(np.uint8)*255
R=np.zeros_like(m)
for p in ([(975,450),(1000,450),(1000,520),(975,520)],[(1010,425),(1080,425),(1080,560),(1040,560)],[(1110,360),(1300,360),(1300,665),(1110,600)]):cv2.fillPoly(R,[np.array(p)],255)
m=cv2.dilate(m&R,np.ones((9,9)));o=cv2.inpaint(o,m,6,cv2.INPAINT_TELEA)
cv2.imwrite('img/bg/build-clean-5.jpg',o,[1,90]);cv2.imwrite('/tmp/wbui/crop.png',cv2.resize(o[270:680,950:1330],None,fx=2,fy=2))
