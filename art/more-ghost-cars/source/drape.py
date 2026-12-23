"""Drops a bed sheet on a car: python drape.py tow | icecream | cart    -> work/drape_<car>.blend. The simulation is the one of last-weapons."""
import os

exec(compile(open(os.path.dirname(os.path.abspath(__file__)) + '/start.py', encoding='utf8').read(), 'start.py', 'exec'))
script = open(LAST + '/source/drape.py', encoding='utf8').read()
for a, b in ((script.split('\n')[1] + '\n', ''), (script.split('\n')[2], "exec(compile(open(HERE+'/cars.py',encoding='utf8').read(),'cars.py','exec'));CAR=ARGS[0];S=begin();C=CARS[CAR]"),
             ('q.bending_stiffness=.12;', "q.bending_stiffness=.12;q.shrink_min=-C.get('grow',0);")):
    assert a in script, a; script = script.replace(a, b)
exec(compile(script, 'drape.py', 'exec'))
