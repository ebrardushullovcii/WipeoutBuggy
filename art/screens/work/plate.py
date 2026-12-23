import cv2,numpy as np
from PIL import Image
im=cv2.imread('../../map-coast/renders/defense.png');c=cv2.imread('cuts/wcannon.png',cv2.IMREAD_UNCHANGED)
# locate the lifted cannon again by matching
b=c[...,:3];m=(c[...,3]>128).astype(np.uint8)
r=cv2.matchTemplate(im,b,cv2.TM_SQDIFF,mask=m*255);_,_,l,_=cv2.minMaxLoc(r);x,y=l;print(l,c.shape)
M=np.zeros(im.shape[:2],np.uint8);M[y:y+c.shape[0],x:x+c.shape[1]]=m*255;M=cv2.dilate(M,np.ones((13,13)))
s=im.copy();ox,oy=205,95;h,w=M.shape
ys,xs=np.where(M>0);s[ys,xs]=im[np.clip(ys+oy,0,h-1),np.clip(xs+ox,0,w-1)]
q=np.array([(880,790),(990,741),(1110,757),(1035,843)]);o=s.copy();cv2.fillPoly(o,[q],(98,104,42));cv2.polylines(o,[q],True,(70,60,30),3,cv2.LINE_AA)
s=cv2.addWeighted(o,.92,s,.08,0)
a=cv2.GaussianBlur(M,(0,0),3)[...,None]/255.;M2=np.zeros_like(M);cv2.fillPoly(M2,[q],255);a=np.maximum(a,cv2.GaussianBlur(M2,(0,0),1)[...,None]/255.);cv2.imwrite('../img/bg/build-clean.jpg',(im*(1-a)+s*a).astype(np.uint8),[1,90])
