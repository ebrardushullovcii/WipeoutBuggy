"""All five effects at work, next to the finished buggy and the finished crowd. Run by stage.py."""
import json
_a = globals().get('ART'); ART = AR; HERE_ = HOME + '/source'; exec(open(HERE_ + '/wear.py').read()); ART = _a
stretch(3, int(os.getenv('AT', '404')), back=7.0, side=-2.1, up=3.8, look=(9, -.9, 1.9))
FX = HOME + '/effect-charms.blend'; Q = json.load(open(HOME + '/places.json'))['cars']['hero-buggy']
def TT(p, r=(0, 0, 0), s=1): return Matrix.Translation(p) @ Matrix.Rotation(radians(r[2]), 4, 'Z') @ Matrix.Rotation(radians(r[1]), 4, 'Y') @ Matrix.Rotation(radians(r[0]), 4, 'X') @ (Matrix.Diagonal((*s, 1)) if isinstance(s, tuple) else Matrix.Scale(s, 4))
# the aerial with a charm on every hook, bent back by the drive
M = CM @ TT(Q['aerial'], (0, 0, 0), Q['size']); k = Q['size']; place(still(FX, 'Aerial', 'Aerial_Drive', 5), M); place(still(FX, 'Aerial_Rod'), CM @ TT(Q['foot'], Q['rod_turn'], (k, k, Q['rod_m'])))
for i, (n, c, f) in enumerate((('CactusHug', 'CactusHug_Wave', 12), ('Snacks', 'Snacks_Swing', 20), ('ShowOff', 'ShowOff_Swing', 8), ('Grudge', 'Grudge_Flap', 60), ('WetSocks', 'WetSocks_Drip', 33), ('CactusHug', 'CactusHug_Hug', 20))):
    lib(FX); L = lib(FX); R_ = L['Aerial_Rig']
    for t_ in R_.animation_data.nla_tracks: t_.mute = t_.name != 'Aerial_Drive'
    LAB.frame_set(5); H = (R_.matrix_world.inverted() @ L['Hook_%d' % (i + 1)].evaluated_get(LAB.view_layers[0].depsgraph).matrix_world).translation.copy()
    place(still(FX, 'Charm_' + n, c, f), M @ TT(H, (0, 0, 180), 1.3))
# the score over the car
if os.getenv('VIEW') != 'aerial': place(still(FX, 'Score_6_5', 'Score_Pop', 25), facing(CM @ V((-1.0, .3, 2.7)), CAM))
# a hot dog on the ground, and one a little farther
HOLES = []
for m, s_ in ((6.6, 1.9), (17, 4.2), (8.2, -5.0)):
    p = road(m, s_)[0]; place(still(FX, 'Pickup_HotDog', 'HotDog_Bob', 16), facing(p, CAM, yaw=14)); HOLES.append((m, s_, 1.0))
# those who have caught something: socks on some that come, notes and spines on those who are turned round
def dress(m, s_, look_, clip_, f, yaw, socks, things, up=0):
    p, an = road(m, s_); W_ = Matrix.Translation(p + Z * up) @ Matrix.Rotation(face_(an) + radians(yaw), 4, 'Z'); HOLES.append((m, s_, .75))
    for me in worn(look_, clip_, f, socks, things): place(me, W_)
    if socks and not up:
        for i in range(4):
            d_ = W_ @ V((.17 if i % 2 else -.17, .6 + .5 * i, 0)); place(ground('Footprint'), Matrix.Translation(on(d_.x, d_.y, .02)) @ W_.to_quaternion().to_matrix().to_4x4())
dress(7.0, -1.3, 'kip', 'Run', 4, 176, True, ('note 1',)); dress(9.8, -2.4, 'bo', 'Run', 14, 168, False, ('note 1', 'note 2', 'note 3')); dress(11.4, -4.7, 'coco', 'Hit', 5, 215, False, ('spines',), .45)
dress(14.5, -6.0, 'june', 'Run', 7, 8, True, ()); dress(12.6, -.6, 'finn', 'Run', 1, -6, True, ()); dress(13.5, -4.0, 'luna', 'Run', 13, 4, True, ()); dress(12.0, 2.6, 'kip', 'Run', 19, -10, True, ())
crowd(100, HOLES, [], near=17, far=60)
if os.getenv('VIEW') == 'aerial': shots([('effects-aerial', CM @ V((.2, 5.2, 3.3)), CM @ V((.55, .54, 2.95)), 50, -.35)])
elif os.getenv('VIEW') == 'seat': shots([('effects-seat', CM @ V((-.33, -.75, 1.75)), road(12, -2)[0] + Z * .5, 24, -.35)])          # what the driver sees, hot dogs on sand and grass
else: views('effects', lens=28)
