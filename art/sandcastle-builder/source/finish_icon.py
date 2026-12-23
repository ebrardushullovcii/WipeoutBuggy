# finish_icon.py: work/icon_sandcastle-builder.png -> icons/sandcastle-builder.png, with the trim, colours and edge of ../../new-enemies/source/finish_icon.py, which is only read
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));t=open(HERE+'/../../new-enemies/source/finish_icon.py',encoding='utf8').read();a="R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))";assert a in t
sys.argv[1:]=['sandcastle-builder'];exec(t.replace(a,'R=os.path.dirname(HERE)'))
