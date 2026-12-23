# icon.py: ../icons/cardboard-sneak.png from work/icon_cardboard-sneak.png (close.py -- icon), with the same trim, colour lift and edge as the other enemies
import os,sys
HOME=os.path.dirname(os.path.abspath(__file__));f=os.path.join(HOME,'../../new-enemies/source/finish_icon.py');t=open(f,encoding='utf8').read()
old="R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))";assert t.count(old)==1
sys.argv=[f,'cardboard-sneak'];exec(compile(t.replace(old,'R=os.path.dirname(HOME)'),f,'exec'))
