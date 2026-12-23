"""Pictures on the real coast map: shot.py <scene in shots> [percent] [samples]. It borrows ../../new-enemies/source/shot.py, and the map is only read."""
import os; __file__ = os.path.abspath(__file__); exec(open(os.path.join(os.path.dirname(__file__), 'base.py'), encoding='utf8').read())
t = open(THEIRS + '/shot.py', encoding='utf8').read()
def swap(old, new):
    global t; assert t.count(old) == 1, old; t = t.replace(old, new)
swap("exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())", ""); swap("S=bpy.context.scene;T0=time.time()", "S=bpy.context.scene;T0=time.time();MAT.clear()")
swap("ROOT+'/leader-chest.blend'", "ART+'/new-enemies/leader-chest.blend'"); OTHERS = ART + '/new-enemies'; CROWD = ART + '/surfers/crowd'
exec(compile(t, 'shot', 'exec'))
