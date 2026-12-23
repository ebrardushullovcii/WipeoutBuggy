"""The coast's test car, art/map-coast/source/roam.py, with the moon's gravity while it flies. On the ground and at take-off nothing changes.
Use it like roam:   import moonroam as roam"""
import design, importlib.util, os, sys
from pathlib import Path
_from = design.HERE.parents[1] / 'map-coast/source/roam.py'; _to = design.HERE.parent / 'work/roam_moon.py'
_text = _from.read_text(encoding='utf8'); _old = 'vz-=9.81*dt;z+=vz*dt;fly+=dt'; assert _text.count(_old) == 1, 'roam.py has changed'
_text = _text.replace(_old, 'vz-=%.4f*dt;z+=vz*dt;fly+=dt' % (9.81 * design.GRAVITY)); _to.parent.mkdir(exist_ok=True)
if not _to.exists() or _to.read_text(encoding='utf8') != _text: _tmp = _to.with_suffix('.%d' % os.getpid()); _tmp.write_text(_text, encoding='utf8'); _tmp.replace(_to)
sys.path.append(str(_to.parent)); from roam_moon import *
