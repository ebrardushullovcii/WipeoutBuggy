"""One car with six weapons, Nana Nitro and the full aerial, all charms at level 3: python car.py <car> <view> [percent] [samples] -> ../work/car-<car>-<view>.png
view: back (behind and to one side), chase (what the player sees, 90 degrees wide). Uses show.py of car-places, so the weapons stand where the game would put them."""
import json, os, sys
_h = os.path.dirname(os.path.abspath(__file__)); _art = os.path.dirname(os.path.dirname(_h)); _car, _view = sys.argv[1:3]; _pc, _n = (sys.argv[3:] + ['100', '32'][len(sys.argv) - 3:])[:2]
sys.dont_write_bytecode = True; _src = _art + '/car-places/source'; sys.path.insert(0, _src)
SETS = json.load(open(_h + '/sets.json')); _q = json.load(open(_art + '/effect-charms/places.json'))['cars'][_car]
__file__ = _src + '/show.py'; s_ = SETS[_car]; sys.argv = ['blender', '--', _car, *map(str, s_['view']), *s_['parts']]
_t = open(__file__, encoding='utf8').read(); _cut = "for x in list(D.objects):x.hide_render=True\ncollection('show')"; assert _t.count(_cut) == 1
_t = _t.replace(_cut, 'aerial_()\n' + _cut); _i = _t.index('bpy.ops.wm.save_as_mainfile'); _t = _t[:_i]
def aerial_():
    g = {'__file__': _h + '/studio.py', '__name__': 'x'}; a = sys.argv; sys.argv = ['x']; exec(open(_h + '/studio.py').read(), g); sys.argv = a; k = _q['size']; T_ = g['T']
    for o in g['dressed'](T_(_q['aerial'], (0, 0, 0), k), g['CHARMS'] + ('Charm_CactusHug 2',), (1.3,) * 6): out.append(o.data)
    rod = g['PIECES']['Aerial_Rod'].data.copy(); M = T_(_q['foot'], _q['rod_turn']); M = M @ Matrix.Diagonal((k, k, _q['rod_m'], 1)); rod.transform(M); out.append(rod)
exec(compile(_t, __file__, 'exec'))
if _view == 'chase':
    import spots as _s; p = V(_s.CARS[_car]['cam']); p.y *= 8.4 / 6.6; p.z *= 4.7 / 3.45           # the owner's own camera since 23 December, the same step back for every car
    q.location = p; d_ = (p - V((0, -6, 1.2))).normalized(); q.rotation_euler = d_.to_track_quat('Z', 'Y').to_euler(); c.sensor_fit = 'HORIZONTAL'; c.angle = radians(90); S.render.resolution_x = 1600; S.render.resolution_y = 900
else: S.render.resolution_x = 1600; S.render.resolution_y = 1300
S.render.resolution_percentage = int(_pc); S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = int(_n); S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.cycles.texture_limit_render = '1024'
S.render.filepath = _art + '/effect-charms/work/car-%s-%s.png' % (_car, _view); S.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True); print('RESULT drawn', _car, _view)
