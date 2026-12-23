# Puts every finished icon of the repo into ../../screens/img/icons at 256 px and lists the borrowed ones that are left. Pillow.
import os,shutil
from PIL import Image
A=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));O=A+'/screens/img/icons/'
U=A+'/screens/unreal/icons/';os.makedirs(U,exist_ok=True)   # the same names at 512 px, for import
# icons/ name -> name in the screens, where it differs
AS={'kite-surfer':'enemy-flyer','car-hunter':'enemy-hunter','crowd-carrier':'enemy-carrier','small-surfer':'enemy-small','surf-van':'enemy-boss-van','board-giant':'enemy-boss','big-tuna':'driver-big-tuna','dj-coconut':'driver-dj-coconut','motorcycle':'car-motorcycle','surfer':'enemy-surfer','tower-breaker':'enemy-breaker','nana-nitro':'driver-nana-nitro','captain-crumbs':'driver-captain-crumbs','pinchy':'driver-pinchy','professor-puddle':'driver-professor-puddle','tina-torque':'driver-tina-torque','lucky-lou':'driver-lucky-lou','monster-truck':'car-monster-truck'}
name=lambda n:AS.get(n.removesuffix('-worried'),n.removesuffix('-worried'))+('-worried' if n.endswith('-worried') else '')
n=0
for d in('icons','weapons-and-items/icons','more-weapons/icons','super-weapons/icons','whale-drop/icons'):
 if os.path.isdir(f'{A}/{d}'):
  for f in sorted(os.listdir(f'{A}/{d}')):
   if f.endswith('.png') and 'overview' not in f:
    im=Image.open(f'{A}/{d}/{f}').convert('RGBA')
    if im.size[0]==im.size[1]:im.resize((256,256),Image.LANCZOS).save(O+name(f[:-4])+'.png');shutil.copyfile(f'{A}/{d}/{f}',U+name(f[:-4])+'.png');n+=1
print(n,'icons copied')
c=open(A+'/screens/CREDITS.md').read();b=[l.split('`')[1] for l in c.splitlines() if l.startswith('| `')]
print('still borrowed:',', '.join(b))
