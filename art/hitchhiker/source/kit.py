# The tools of ../new-enemies (mesh, rig, movements), with this folder's own picture. exec this file from a script next to it.
import os,sys
SRC=os.path.dirname(os.path.abspath(__file__));NE=os.path.normpath(SRC+'/../../new-enemies/source');sys.dont_write_bytecode=True
exec(open(NE+'/kit.py').read().replace("'NewEnemies_ORM'","'Hitchhiker_ORM'").replace("'NewEnemies_'+where","'Hitchhiker_'+where").replace("'M_NewEnemies'","'M_Hitchhiker'").replace("m.use_nodes=True;",""))
exec(open(NE+'/people.py').read().split('# ---------------------------------------------------------------- rubber surfer')[0])
exec(open(NE+'/moves.py').read().split('# ================================================================ rubber surfer')[0])
def hp(x,y,v):return V((.277*x,-.095+.277*y,1.235+.535*v))       # head space, like in the crowd's people.py: half head widths, 0 chin to 1 crown
_t=open(NE+'/moves.py').read();_t=_t[_t.index('def bake('):];_l=_t.split('\n');exec('\n'.join(_l[:1]+[x for x in _l[1:next((i for i,x in enumerate(_l) if i and x[:1] not in(' ','')),len(_l))]]))
