"""Puts weapons on the car the way the game would choose, for the pictures: weapons.py <name> part part ... -> work/weapons_<name>.blend. Uses art/car-places/source/show.py, which is only read."""
import os, sys
MINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC_ = os.path.dirname(MINE) + '/car-places/source'; sys.path[:] = [SRC_] + [p for p in sys.path if os.path.abspath(p or '.') != MINE + '/source']; sys.dont_write_bytecode = True
ask = sys.argv[sys.argv.index('--') + 1:]; import bpy, spots; spots.CARS['bumper-car'] = dict(size=.62)
t = open(SRC_ + '/show.py', encoding='utf8').read(); t = t[:t.index("C={'hero-buggy'")]; sys.argv = ['x', '--', 'bumper-car', '0', '0', '0', *ask[1:]]; __file__ = SRC_ + '/show.py'; exec(compile(t, 'show.py', 'exec'))
obs = set()
for i, m in enumerate(out): o = bpy.data.objects.new('part_%d' % i, m); obs.add(o)
for n in need: obs.add(bpy.data.objects.new('need_' + n, None))
os.makedirs(MINE + '/work', exist_ok=True); bpy.ops.file.pack_all(); bpy.data.libraries.write(MINE + '/work/weapons_%s.blend' % ask[0], obs, fake_user=True, compress=True); print('RESULT', ask[0], len(out), 'pieces, racks', sorted(need))
