# Opens an evolution's file and its GLB again and compares them: python verify.py nest-egg|bubble-wrap. Checks triangles, sizes, weights, packed maps, loop seams and every clip at five frames
import os, sys
D_ = os.path.dirname(os.path.abspath(__file__)); SET = sys.argv[1]; EVO = os.path.normpath(os.path.join(D_, '..', '..', SET)); t = open(os.path.join(D_, '..', '..', '..', 'super-weapons', 'source', 'verify.py'), encoding='utf8').read()
for a, b in (("R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))", "R=%r" % EVO), ("ONCE=(", "ONCE=('Egg_Drop','Egg_Hatch','_Grow','_Burst',"), ("s.render.fps=30", "s.render.fps=24")):
    assert a in t, a
    t = t.replace(a, b)
t = t[:t.index("SK={o.name")] + "print('OUT PROBLEMS',bad)"; exec(t)
