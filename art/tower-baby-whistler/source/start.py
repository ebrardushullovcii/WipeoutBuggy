"""The helpers of last-weapons and tower-babies, with this folder's map. Every other script starts with this one."""
import os

BABIES_HOME = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tower-babies')
for script in ('start.py', 'babies.py'): exec(compile(open(BABIES_HOME + '/source/' + script, encoding='utf8').read(), script, 'exec'))      # SOURCE and HOME become this folder, so it reads our regions and maps
