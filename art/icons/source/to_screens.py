# Puts every finished icon of the repo into ../../screens/img/icons at 256 px and lists the borrowed ones that are left. Pillow.
import os
from PIL import Image
A=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));O=A+'/screens/img/icons/'
U=A+'/screens/unreal/icons/';os.makedirs(U,exist_ok=True)   # the same names at 512 px, for import
# icons/ name -> name in the screens, where it differs
AS={'kite-surfer':'enemy-flyer','car-hunter':'enemy-hunter','crowd-carrier':'enemy-carrier','small-surfer':'enemy-small','surf-van':'enemy-boss-van','board-giant':'enemy-boss','big-tuna':'driver-big-tuna','dj-coconut':'driver-dj-coconut','motorcycle':'car-motorcycle','surfer':'enemy-surfer','tower-breaker':'enemy-breaker','nana-nitro':'driver-nana-nitro','captain-crumbs':'driver-captain-crumbs','pinchy':'driver-pinchy','professor-puddle':'driver-professor-puddle','tina-torque':'driver-tina-torque','lucky-lou':'driver-lucky-lou','sir-floats':'driver-sir-floats','kevin-the-intern':'driver-kevin-the-intern','monster-truck':'car-monster-truck','tow-truck':'car-tow-truck','ice-cream-truck':'car-ice-cream-truck','lawnmower':'car-lawnmower','bumper-car':'car-bumper-car','swan-boat':'car-swan-boat','dragster':'car-dragster','stretch-limo':'car-stretch-limo','snow-cat':'car-snow-cat','popcorn-harvester':'car-popcorn-harvester','runaway-piano':'car-runaway-piano','lost-luggage':'car-lost-luggage','flying-saucer':'car-flying-saucer','brrnard':'driver-brrnard','scaredy-crow':'driver-scaredy-crow','bella-forte':'driver-bella-forte','captain-jetlag':'driver-captain-jetlag','auntie-gravity':'driver-auntie-gravity','kite-captain':'enemy-boss-kite-captain','shark-rider':'enemy-boss-shark-rider','surfer-king':'enemy-boss-surfer-king'}
def name(n):
 # keeps -small and -worried at the end
 b=n.removesuffix('-worried').removesuffix('-small');return AS.get(b,b)+n[len(b):]
def committed(folder):
 # icons of the other folders count only once they are committed, and exactly as committed: {name: picture}
 import subprocess,io
 g=lambda *a:subprocess.run(['git','-C',A,*a],capture_output=True,check=True).stdout
 return {os.path.basename(f)[:-4]:Image.open(io.BytesIO(g('show','HEAD:./'+f))) for f in g('ls-tree','--name-only','HEAD',folder+'/').decode().split() if f.endswith('.png')}
def put(im,f):
 # only writes what really changed, because every version stays in the repo
 if os.path.exists(f):
  o=Image.open(f).convert('RGBA')
  if o.size==im.size and o.tobytes()==im.tobytes():return 0
 im.save(f,optimize=True);return 1
n=0
for d in('icons','weapons-and-items/icons','more-weapons/icons','last-weapons/icons','super-weapons/icons','whale-drop/icons','finds/icons','reaction-stickers/icons','steady-weapons/icons'):
 for f,im in ({f[:-4]:Image.open(f'{A}/icons/{f}') for f in sorted(os.listdir(A+'/icons')) if f.endswith('.png') and 'overview' not in f} if d=='icons' else committed(d)).items():
  im=im.convert('RGBA')
  if im.size[0]==im.size[1]:n+=put(im.resize((256,256),Image.LANCZOS),O+name(f)+'.png')+put(im,U+name(f)+'.png')
# towers made by other people bring one icon.png each
TOWERS={'decoy-tower':'tower-decoy','whirlpool-tower':'tower-whirlpool','ramp-tower':'tower-ramp','lighthouse-tower':'tower-lighthouse','lifeguard-tower':'tower-lifeguard'}
for d,k in TOWERS.items():
 im=committed(d).get('icon') or committed(d+'/renders').get('icon')
 if im:im=im.convert('RGBA');n+=put(im.resize((256,256),Image.LANCZOS),O+k+'.png')+put(im,U+k+'.png')
print(n,'pictures changed')
c=open(A+'/screens/CREDITS.md').read();b=[l.split('`')[1] for l in c.splitlines() if l.startswith('| `')]
print('still borrowed:',', '.join(b) or 'none')
