# jpg.py <work picture> <name> [width]: a small JPG for the repo, under 400 KB
import sys;from PIL import Image
im=Image.open(sys.argv[1]).convert('RGB');w=int(sys.argv[3]) if len(sys.argv)>3 else im.width;im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS) if w!=im.width else im
import io
for q in range(90,40,-5):
 b=io.BytesIO();im.save(b,'JPEG',quality=q,optimize=True,progressive=True)
 if b.tell()<390000:break
open('../renders/%s.jpg'%sys.argv[2],'wb').write(b.getvalue());print(sys.argv[2],im.size,b.tell()//1024,'KB')
