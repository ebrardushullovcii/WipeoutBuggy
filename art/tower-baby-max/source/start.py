"""The helpers of last-weapons and tower-babies, with this folder's own map. Every other script starts with this one."""
import os

BABIES_HOME = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'tower-babies')
for script in ('start.py', 'babies.py'):      # SOURCE and HOME become this folder, so it reads our regions and maps. The names change too, or the game would mix up the two maps
    exec(compile(open(BABIES_HOME + '/source/' + script, encoding='utf8').read().replace("'Babies_", "'Baby_Max_").replace("'M_Babies_'", "'M_Baby_Max_'"), script, 'exec'))
