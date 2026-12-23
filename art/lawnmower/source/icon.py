"""The mower's icon, with the light, camera and edges of art/icons, which is only read: python icon.py -> ../icon.png, 512 x 512, transparent"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__)); HOME_ = os.path.dirname(HERE_); ICONS = os.path.join(os.path.dirname(HOME_), 'icons', 'source'); RAW = os.path.join(HOME_, 'work', 'icon'); os.makedirs(RAW, exist_ok=True); os.environ['ONLY'] = 'lawnmower'; sys.argv = sys.argv[:1]
s = open(os.path.join(ICONS, 'cast.py'), encoding='utf8').read()
for a, b in (("+'/common.py').read())\n", "+'/common.py').read());OUT=%r\n" % RAW), ("F={'kite-surfer'", "F={'lawnmower':'lawnmower/lawnmower','kite-surfer'"), ("SHOT={'kite-surfer'", "SHOT={'lawnmower':(34,11,None,1,None),'kite-surfer'")): assert s.count(a) == 1, a; s = s.replace(a, b)
G = {'__file__': os.path.join(ICONS, 'cast.py'), '__name__': 'cast'}; exec(compile(s, 'cast.py', 'exec'), G)
from PIL import Image
sys.path.insert(0, ICONS); sys.dont_write_bytecode = True
from finish import finish
finish(Image.open(RAW + '/lawnmower.png').convert('RGBA')).save(HOME_ + '/icon.png'); print('RESULT icon')
