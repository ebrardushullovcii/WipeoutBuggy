# jpg.py: the finished pictures of work/ as JPGs under 400 KB in renders/
import os,io;from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.makedirs(R+'/renders',exist_ok=True)
N={'opening':'opening','smash':'smash','far':'crowd','desert':'desert','dam':'dam','studio-desert':'desert-hotel','studio-dam':'dam-hotel',**{'studio-'+n:n for n in('face','builder','back','hotel','door','sign','stages','break','moves','desert-him','dam-him')}}
for a,b in N.items():
 im=Image.open(R+'/work/%s.png'%a).convert('RGB')
 for q in range(92,40,-4):
  o=io.BytesIO();im.save(o,'JPEG',quality=q,optimize=True,progressive=True)
  if o.tell()<390000:break
 open(R+'/renders/%s.jpg'%b,'wb').write(o.getvalue());print(b,im.size,q,o.tell()//1024,'KB')
