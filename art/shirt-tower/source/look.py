"""Quick looks on the plain background.
python look.py "t,s[,Clip,seconds]" "x,y,z,width,azimuth,height" out.jpg [px] [samples]     several views: separate with ;  out gets a number"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
A = sys.argv[1:]; from stage import *
T = A[0].split(','); VW = [list(map(float, q.split(','))) for q in A[1].split(';')]; OUT = A[2]; PX = int(A[3]) if len(A) > 3 else 700; SPP = int(A[4]) if len(A) > 4 else 12
g = model(); sc = bpy.context.scene; cpu(sc, SPP); pose, show, hide = {}, (), ()
if len(T) > 2: import moves; pose, show, hide = moves.pose(g, T[2], float(T[3]))
show = list(show) + (os.getenv('SHOW') or '').split()
tower(g, int(T[0]), int(T[1]), pose=pose, show=show, hide=hide); print('TRI', sum(g['tri'](g['P'][n]) for n in g['visible'](int(T[0]), int(T[1]))))
for i, (x, y, z, w, az, el) in enumerate(VW):
    for o in list(sc.collection.objects):
        if o.name.split('.')[0] in ('L', 'floor'): bpy.data.objects.remove(o)
    studio(sc, (x, y, z), w, az); around(OUT if len(VW) == 1 else OUT[:-4] + str(i) + OUT[-4:], (x, y, z), w, az, el, (PX, PX), sc)
