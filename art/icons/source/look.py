# quick check: python look.py out.png name ...   300 px on the loot sign teal, 58 px on the HUD navy, on grass, and both in gray
import sys,os
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=os.path.dirname(R);out,*N=sys.argv[1:]
def load(n):
 for d in(R,A+'/weapons-and-items/icons',A+'/more-weapons/icons',A+'/super-weapons/icons',A+'/screens/img/icons'):
  if os.path.exists(f'{d}/{n}.png'):return Image.open(f'{d}/{n}.png').convert('RGBA')
c=5;big=300;r=(len(N)+c-1)//c;W=c*(big+20)+20;H=r*(big+20)+20+4*76;S=Image.new('RGB',(W,H),(12,135,132))
for i,n in enumerate(N):q=load(n).resize((big,big),Image.LANCZOS);S.paste(q,(20+i%c*(big+20),20+i//c*(big+20)),q)
y=r*(big+20)+20
for k,bg in enumerate(((29,51,73),(110,165,70),(29,51,73),(110,165,70))):
 b=Image.new('RGB',(W,76),bg)
 for i,n in enumerate(N):q=load(n).resize((58,58),Image.LANCZOS);b.paste(q,(14+i*76,9),q)
 S.paste(b.convert('L').convert('RGB') if k>1 else b,(0,y+k*76))
S.save(out)
