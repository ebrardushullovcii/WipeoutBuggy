# The kit of the super weapons and the finished Ghost army next door, with this folder as the place where files are saved.
# Nothing there is changed, and the paint is the map that Ghost army and Storm grid already share, so no new texture is needed.
import os
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(HERE, '..', '..', '..')); SUPER = os.path.join(ART, 'super-weapons', 'source')
_own, __file__ = __file__, os.path.join(SUPER, 'ghost_army.py')
exec(open(__file__, encoding='utf8').read())
__file__, ART, ROOT = _own, os.path.normpath(os.path.join(HERE, '..', '..', '..')), os.path.dirname(HERE)
_t = open(os.path.join(SUPER, 'kit.py'), encoding='utf8').read(); _a = 'os.path.dirname(ROOT)'
assert _a in _t, 'the shared kit has changed'
exec(_t[_t.index("QUAD={"):].replace(_a, 'ART'))     # the helpers that borrow finished parts look for them from this folder
KEEP, LODS = (), {}
