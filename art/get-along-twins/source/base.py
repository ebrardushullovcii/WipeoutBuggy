# The tools of ../../new-enemies/source, only read, never changed. exec this file: it fills the caller's globals.
import os, sys
SRC = os.path.dirname(os.path.abspath(__file__)); THEIRS = os.path.normpath(os.path.join(SRC, '../../new-enemies/source'))
def borrow(name, *swaps, upto=None):
    t = open(os.path.join(THEIRS, name), encoding='utf8').read()
    for a, b in swaps: assert t.count(a) == 1, (name, a, t.count(a)); t = t.replace(a, b)
    return compile(t[:t.index(upto)] if upto else t, name, 'exec')
exec(borrow('kit.py', ("img('NewEnemies_'+where)", "img('Twins_'+where)"), ("img('NewEnemies_ORM','Non-Color')", "img('Twins_ORM','Non-Color')"), ("'M_NewEnemies'", "'M_Twins'")))
exec(borrow('people.py', upto='# ---------------------------------------------------------------- rubber surfer'))
exec(borrow('lighter.py'))
exec(open(os.path.join(SRC, 'twins.py'), encoding='utf8').read())
