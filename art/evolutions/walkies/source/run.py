"""python run.py package | look | check | pictures | stage ... : see the README. The tools are the ones of the frying pan next door"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); TOOLS = os.path.join(HERE, '..', '..', 'frying-pan', 'source'); WHAT = sys.argv.pop(1)
exec(open(TOOLS + '/bench.py', encoding='utf8').read())
exec(open(HERE + '/walkies.py', encoding='utf8').read())
if WHAT == 'package': package()
else:
    own = HERE + '/%s.py' % WHAT; exec(open(own if os.path.exists(own) else TOOLS + '/%s.py' % WHAT, encoding='utf8').read())
