# The beach every tower gets its pictures on. Expects kit.py and a tower to be loaded. env: PCT, SPP, OUT
ART=os.path.abspath(os.path.join(SRC,'../..'))
_t=open(ART+'/lightning-tower/source/stage.py',encoding='utf8').read()
_t=_t[_t.index("with bpy.data.libraries.load"):_t.index("def tower(st,ov")]+_t[_t.index("def shoot("):]
exec(compile(_t.replace("ART+'/hero-buggy/buggy.blend'","ART+'/hero-buggy/buggy.blend'"),'stage','exec'))
