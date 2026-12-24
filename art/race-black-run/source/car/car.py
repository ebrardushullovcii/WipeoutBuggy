"""The game's own driving code on any map, without Unreal. car.cpp has the details. From map-moon, with gravity that can change from place to place.

    import car; car.use(H, x0, y0, cell); r = car.go(x, y, heading, seconds=20, gravity=.4)

H is one height per point in metres, rows from south to north. Compiles itself the first time, needs g++."""
import ctypes as C, os, subprocess
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; GAME = HERE.parents[3] / 'Game/Source/WipeoutBuggy'; OUT = HERE.parents[1] / 'work'; LIB = OUT / 'car.so'
FIELDS = 'x y heading speed seconds gravity edge_a edge_b edge_in edge_up why_from why_to why_height flip_min_air vx vy vz'.split()
NAMES = 'why dist air flown hops longest landings bad hardest flips lying x y z far high touches slowest slow lost fastest time thrown hung'.split()      # what drive() in car.cpp gives back
LAND = 'x y length seconds before upright keep touches'.split()      # one row per landing after a jump of 6 m: speed before, the most it leaned over in the 0.8 s after it (1 upright, 0 on its side), share of speed kept


class Drive(C.Structure):
    _fields_ = [(n, C.c_double) for n in FIELDS] + [(n, C.c_int) for n in ('car', 'npath', 'reached')] + [('path', C.c_void_p)] + [(n, C.c_double) for n in ('throttle', 'steer', 'boost_from', 'boost_to', 'fill')] + [('wander', C.c_int), ('spend', C.c_double), ('gain', C.c_double), ('air_gas', C.c_double)]


def library():
    src = [HERE / 'car.cpp', HERE / 'stub/unreal.h', GAME / 'BuggySim.cpp', GAME / 'BuggySim.h', GAME / 'BuggyTuning.h']
    if not LIB.exists() or LIB.stat().st_mtime < max(f.stat().st_mtime for f in src):
        OUT.mkdir(exist_ok=True); tmp = OUT / ('car-%d.so' % os.getpid()); subprocess.run(['g++', '-O2', '-std=c++20', '-shared', '-fPIC', '-w', '-I', HERE / 'stub', '-I', GAME, HERE / 'car.cpp', '-o', tmp], check=True); tmp.replace(LIB)
    return C.CDLL(str(LIB))


L = library(); L.world.argtypes = [C.c_void_p, C.c_int, C.c_int, C.c_double, C.c_double, C.c_double, C.c_int]; L.fade.argtypes = [C.c_void_p]; L.drive.argtypes = [C.c_void_p, C.c_void_p, C.c_void_p, C.c_int, C.c_void_p, C.c_int, C.c_void_p]; keep = None


def use(H, x0, y0, cell=1., kind=0):
    """kind: 0 dirt, 2 grass, 3 sand."""
    global keep; keep = np.ascontiguousarray(H, 'f4'); L.world(keep.ctypes.data, keep.shape[1], keep.shape[0], x0, y0, cell, kind)


def fade(G):
    """Share of gravity in the air, one per point of the height map. None is the same everywhere."""
    global keep_fade; keep_fade = None if G is None else np.ascontiguousarray(G, 'f4'); L.fade(None if G is None else keep_fade.ctypes.data)


def go(x, y, heading, speed=14., path=None, trace=False, **more):
    d = Drive(x=x, y=y, heading=heading, speed=speed, seconds=20., gravity=1., edge_a=300., edge_b=255., why_from=1e9, why_to=1e9, car=1, throttle=1., boost_from=1e9, boost_to=1e9, air_gas=9.)
    for k, v in more.items(): setattr(d, k, v)
    if path is not None: q = np.ascontiguousarray(path, 'f8')[:, :2].copy(); d.path = q.ctypes.data; d.npath = len(q)
    out = np.zeros(24); n = C.c_int(); land = np.zeros((400, 8)); t = np.zeros((int(d.seconds * 30) + 2, 10)) if trace else None
    L.drive(C.byref(d), out.ctypes.data, t.ctypes.data if trace else None, len(t) if trace else 0, land.ctypes.data, 400, C.byref(n)); r = dict(zip(NAMES, out)); r['land'] = land[:n.value]; r['reached'] = d.reached
    if trace: r['trace'] = t[(t[:, 2] != 0) | (t[:, 0] != 0)]
    return r
