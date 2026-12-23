"""Imports the .glb files again and compares them with the .blend: triangles, weights, loop seams, poses, textures. python check.py <evolution>"""
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
load(MODEL); code = open(LAST + '/source/check.py', encoding='utf8').read(); exec(code[code.index('bad=[]'):])
