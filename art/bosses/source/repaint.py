"""Redraw only the named decals: python repaint.py board_front mum"""
import ast, os, sys
here = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(here, 'decals.py')).read()
want = set(sys.argv[1:]); alias = {'nope': {'board_front'}}
keep = []; group = []
for n in ast.parse(src).body:
    lit = {c.value for c in ast.walk(n) if isinstance(c, ast.Constant) and isinstance(c.value, str)}
    if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.ClassDef)): keep.append(n); continue
    text = ast.get_source_segment(src, n)
    if isinstance(n, ast.Assign) and text.startswith('a = Art'): group = [n]
    elif group: group.append(n)
    elif isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func, 'id', '') in ('nope', 'side'):
        if (alias.get(n.value.func.id, set()) | lit) & want: keep.append(n)
    elif isinstance(n, ast.For):
        if any(w.startswith('van_eyes') for w in want): keep.append(n)
    else: keep.append(n)
    if group and ('a.save(' in text):
        if lit & want: keep += group
        group = []
exec(compile(ast.Module(keep, []), 'decals.py', 'exec'), {'__name__': 'decals', '__file__': os.path.join(here, 'decals.py')})
