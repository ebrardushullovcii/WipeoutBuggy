"""Does every set of six weapons with the evolved fry box among them still fit on the car? python fit_sets.py [old]

Runs the crab airport's check, so the place solver of more-weapons with all super weapons, for the evolved fry box instead of the airport.
With `old` it does the same for the finished fry box, to compare. Writes only into art/more-weapons/work, which Git ignores.
"""
import os
import sys

OLD = 'old' in sys.argv; HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
__file__ = ART + '/super-weapons-cloud/crab-bombers/source/fit_sets.py'
check = open(__file__, encoding='utf8').read()


def swap(old, new):
    global check
    if old not in check: raise SystemExit('the check of the crab airport has changed: ' + old)
    check = check.replace(old, new)


if not OLD:
    swap('PARTS[n_]=p_;FILES[f_]=[n_]\\n"', 'PARTS[n_]=p_;FILES[f_]=[n_]\\nfor q_ in FILES.values():\\n if \'FryBox\' in q_:q_.remove(\'FryBox\')\\nFILES[\'evolutions/finders-keepers/finders-keepers.blend\']=[\'FryBox\']\\n"')
swap("q+('CrabTower',)", "q+('FryBox',)"); swap("n!='CrabTower'", "n!='FryBox'"); swap('sets with the airport', 'sets with the fry box')
exec(check)
