# Reads the tools of ../../new-enemies/source and never changes them. exec this file: it needs the caller's globals.
import os, sys
SRC = os.path.dirname(os.path.abspath(__file__)); THEIRS = os.path.normpath(os.path.join(SRC, '../../new-enemies/source'))
def borrow(name, *swaps):
    t = open(os.path.join(THEIRS, name), encoding='utf8').read()
    for a, b in swaps: assert t.count(a) == 1, (name, a, t.count(a)); t = t.replace(a, b)
    return compile(t, name, 'exec')
exec(borrow('kit.py', ("img('NewEnemies_'+where)", "img('TireRoller_'+where)"), ("img('NewEnemies_ORM','Non-Color')", "img('TireRoller_'+where+'_ORM','Non-Color')"), ("'M_NewEnemies'", "'M_TireRoller'")))
exec(borrow('people.py'))
exec(borrow('moves.py'))
exec(open(os.path.join(SRC, 'roller.py'), encoding='utf8').read())
exec(open(os.path.join(SRC, 'rolling.py'), encoding='utf8').read())
