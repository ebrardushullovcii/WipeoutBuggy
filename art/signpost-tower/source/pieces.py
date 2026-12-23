"""The loose pieces: a sign that falls from the sky, the floating umbrella, bus number 9 and the double-decker. Runs after build.py, into L.

python pieces.py        lists the triangles
"""
import os

if 'P' not in globals(): exec(open(os.path.dirname(os.path.abspath(__file__)) + '/build.py', encoding='utf8').read())
tower_, L = dict(P), {}
P.clear()
AXLES = {'FL': (1.18, -2.75), 'FR': (-1.18, -2.75), 'BL': (1.18, 2.55), 'BR': (-1.18, 2.55)}      # his left is +X
WHEEL_R = .76


def empty(name):
    o = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(o)
    o['pivot'] = (0, 0, 0)
    P[name] = o


start()
for name, word, m, w, end, tip, h, lean in (('Sign_Ground', 'here', cream, navy, .62, 1.06, .50, -6), ('Sign_Ground_2', 'mum', orange, cream, .66, 1.08, .46, 5), ('Sign_Ground_3', 'shortcut', navy, cream, .92, 1.32, .44, -4)):
    lat(O, Z, [(-.30, .01), (.0, .065), (1.98, .055), (2.02, .02)], wood, 8, False)                     # the point goes 30 cm into the ground
    arrow(V((0, -.09, 1.62)), 0, .74, -.56, end, tip, h, .10, m, word, w, lean)
    for x in (-.62, -.60): bolt(V((-.60, -.155, 1.62 + (x + .61) * 14)), F, .03, steel)
    lat(O, Z, [(-.02, .30), (.05, .24), (.12, .09)], concrete, 9)
    done(name, O)

brolly_open(.75, (orange, cream), 8, 1.35)
done('Guide_Umbrella', O)

for name, double in (('Bus', False), ('Bus_Double', True)):
    empty(name)
    bus_body(double=double)
    done(name + '_Body', (0, 0, WHEEL_R), name)
    for n, (x, y) in AXLES.items():
        s = 1 if x > 0 else -1
        moved(Matrix.Translation((x, y, WHEEL_R)), bus_wheel, s)
        done('%s_Wheel_%s' % (name, n), (x, y, WHEEL_R), name)
bus_deck()
done('Bus_Double_Deck', (0, 0, WHEEL_R), 'Bus_Double_Body')
L.update(P); P.clear(); P.update(tower_)
SHOWN = {'Sign_Ground': ['Sign_Ground'], 'Sign_Ground_2': ['Sign_Ground_2'], 'Sign_Ground_3': ['Sign_Ground_3'], 'Guide_Umbrella': ['Guide_Umbrella'], 'Bus': [n for n in L if n.startswith('Bus_') and 'Double' not in n], 'Bus_Double': [n for n in L if n.startswith('Bus_Double_')]}
bpy.context.view_layer.update()

if __name__ == '__main__' and os.path.basename(sys.argv[0]) == 'pieces.py':
    for k, v in SHOWN.items():
        pts = [L[n].matrix_world @ q.co for n in v for q in L[n].data.vertices]
        print(k, sum(tris(L[n]) for n in v), [(round(min(p[i] for p in pts), 2), round(max(p[i] for p in pts), 2)) for i in range(3)])
