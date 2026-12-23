"""Builds an evolution with two lighter versions of every piece and saves <evolution>.blend and three .glb files: python package.py <evolution>"""
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
load(MODEL); exec(open(LAST + '/source/lighter.py', encoding='utf8').read())
# the saving and exporting part of the last four weapons, without their places on the car
code = open(LAST + '/source/package.py', encoding='utf8').read(); code = code[code.index('for n,p in INSPECT'):]
a = code.index("exec(open(SRC+'/place_list.py')"); b_ = code.index('\n', a); code = code[:a] + 'SPOTS={}' + code[b_:]
s = begin(); R_ = build(); exec(code)
