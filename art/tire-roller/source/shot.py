"""Pictures on the real coast map: shot.py -- <ram|roll|crowd> [percent] [samples]
Borrows the stage, the buggy with Nana and the surfers from ../../new-enemies/source/shot.py and never changes it. The map is only read. The scenes are in shots."""
import os; exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.py')).read())
exec(borrow('shot.py', ("exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())", 'pass'), ("ROOT+'/%s-last.blend'%kind", "ART+'/last-weapons/%s-last.blend'%kind"), ("gpu();S.render.engine='CYCLES'", "gpu();S.cycles.denoiser='OPENIMAGEDENOISE';S.render.engine='CYCLES'"), ('exec(SCENE)', 'pass')))
def ours(clip_, f, lv=(0,), eyes=False):
    """him, frozen at one or more frames: gives (meshes by name, ...) like cast"""
    return cast('tire-roller', ['surfer-tire_LOD%d' % l for l in lv] + (['surfer-tire-dizzy_LOD%d' % l for l in lv] if eyes else []), clip_, f)
exec(SCENE)
