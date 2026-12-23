# Does the sergeant on top of the gumball machine touch another weapon's part, the car or the driver, in any frame? python fit.py
# Uses the place solver of more-weapons with one more part. Keeps its sweeps in more-weapons/work, which git ignores.
import os, sys
D_ = os.path.dirname(os.path.abspath(__file__)); ART_ = os.path.normpath(os.path.join(D_, '..', '..', '..')); MW_ = os.path.join(ART_, 'more-weapons', 'source'); __file__ = os.path.join(MW_, 'places.py'); t = open(__file__, encoding='utf8').read(); sys.path.insert(0, MW_); sys.argv = ['x', '--']; sys.dont_write_bytecode = True
a = "exec(open(SRC+'/place_list.py').read())"; assert a in t
t = t.replace(a, a + "\nPARTS['BroodNest']=dict(weapon='Nest Egg',root='BroodNest',step=2,spots=[((-.93,1.20,2.34),180,'On the gumball machine')]);FILES['evolutions/nest-egg/nest-egg.blend']=['BroodNest']").replace("print('RESULT", "print('OUT")
for a, b in (("NODE[n,i]=place(v,f,q)", "NODE[n,i]=place([x*.8 for x in v] if n=='BroodNest' else v,f,q)"), (" if a[0]!=b[0] and hit(", " if 'BroodNest' in (a[0], b[0]) and hit("), ("for k in K:\n lo,hi", "for k in [('BroodNest', 0)]:\n lo,hi")): assert a in t; t = t.replace(a, b)     # only the new part, the others are tested in more-weapons
exec(t[:t.index("BIT={k:1<<i")])
print('OUT FIT the sergeant touches:', sorted('%s %d (%s)' % (a, b + 1, PARTS[a]['weapon']) for a, b in X_['BroodNest', 0]))
