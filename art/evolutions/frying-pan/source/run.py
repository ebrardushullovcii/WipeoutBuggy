"""python run.py package | look ... : see the README"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); WHAT = sys.argv.pop(1)
exec(open(HERE + '/bench.py', encoding='utf8').read())
exec(open(HERE + '/pan.py', encoding='utf8').read())
if WHAT == 'package': package()
else: exec(open(HERE + '/%s.py' % WHAT, encoding='utf8').read())
