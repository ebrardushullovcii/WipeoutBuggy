# Part of pictures.py: who stands where. Everybody looks to -Y at 0 degrees.
WHO = ['kip', 'coco', 'finn', 'luna', 'bo', 'june']


def waiters(spots, clip='Run', seed=2):
    """Every third one is a waiter with a tray and a bow tie."""
    r = random.Random(seed)
    for i, (x, y, a) in enumerate(spots): surfer(WHO[i * 5 % 6], clip, r.choice((1, 4, 7, 10, 13)), at(x, y, a + r.uniform(-9, 9)), 'hand.R' if i % 3 == 0 else False, 1)
def butter(x, y, s=1, a=0): return prop('Thermidor_Butter', at(x, y, a, .02, s))
def prop(name, place): return freeze([o for o in load(os.path.join('bosses', 'lord-thermidor', 'thermidor-props.blend'), 'props') if o.name.split('.')[0] == name], place)
def tilt(x=0, y=0, z=0): return Matrix.Rotation(radians(z), 4, 'Z') @ Matrix.Rotation(radians(y), 4, 'Y') @ Matrix.Rotation(radians(x), 4, 'X')


def size():
    lord_('Roll', 1, 0, at(0, 0, -14)); buggy(-10.6, -4, 24); surfer('kip', 'Idle', 6, at(-6.6, -5.5, -6)); surfer('luna', 'Idle', 14, at(7.2, -4.2, 8), 'hand.R'); tiny(at(14.5, 1.5, -12)); shoot('size', (-3, -47, 7.5), (1.6, 0, 5.2), 45)
def hero():
    lord_('Ring', 24, 0, at(0, 0, 6)); buggy(-9.4, -13.5, 140); butter(6.5, -9.5, .8, 40)
    waiters([(7.5, -3.5, 10), (10.5, 1, 14), (-9, 2, -20), (-11, -3, -30), (13.5, -4, 5), (-13.5, 4, -10), (9, 6, 10), (15, 6, 8), (-10, 8, -8), (18, 1, 10), (-16.5, 0, -24), (5.5, 10, 0)])
    shoot('hero', (-10.5, -31, 3.0), (-.6, 0, 5.3), 36)
def driver():
    lord_('Butter', 36, 0, at(0, 0, -6)); buggy(1.6, -27, 176); butter(-5, -13, .9, 20); butter(9, -8, .8, 100); waiters([(8, 2, 10), (-9, 1, -10), (12, 5, 6), (-13, 6, -8), (-7.5, 9, 0), (16, 0, 14)])
    shoot('driver', (3.6, -41, 6.0), (.4, 0, 1.6), 31)
def face(): lord_('Roll', 1, 0); shoot('face', (-3.2, -16, 10), (.1, -.8, 8.6), 58, (1400, 1000))
def back(): lord_('Roll', 1, 0, at(0, 0, 152)); shoot('back', (0, -33, 10), (.4, -1.6, 4.9), 52, (1400, 1000))
def belly():
    lord_('Belly_Loop', 13, 1, at(0, 0, 4)); buggy(-8.2, -9.6, 128); shoot('belly', (-7.5, -29, 10.5), (-1.6, -2.6, 4.3), 37)


def damage(): sheet('damage', [(n, lambda c=c, f=f, k=k: lord_(c, f, k, at(0, 0, -12)), (-3, -36, 8), (0, 0, 5.4), 66) for k, (n, c, f) in enumerate((('100 %', 'Roll', 1), ('UNDER 66 %', 'Roll', 1), ('UNDER 33 %', 'Roll', 1), ('BEATEN', 'Bath_Loop', 1)))], 2, (900, 780))
def moving():
    C = ((-9, -38, 8), (0, 0, 5.4), 54); P = [('ENTRANCE', 'Entrance', 44, 0), ('SNIP', 'Snip', 40, 1), ('BUTTER', 'Butter', 36, 0), ('RING', 'Ring', 24, 0), ('SLIDE', 'Slide_L', 9, 0), ('ATTACK', 'Attack', 34, 1), ('TIP', 'Tip', 12, 1), ('BELLY', 'Belly_Loop', 13, 1), ('STUNNED', 'Stunned', 14, 2)]
    sheet('moves', [(n, lambda c=c, f=f, k=k: lord_(c, f, k), *C) for n, c, f, k in P], 3, (640, 560))
def ending():
    C = ((-7, -30, 7), (0, 0, 3.4), 46); P = [('WIPEOUT 40', 'Wipeout', 40, 2), ('WIPEOUT 84', 'Wipeout', 84, 3), ('WIPEOUT 146', 'Wipeout', 146, 3)]
    sheet('ending-steps', [(n, lambda c=c, f=f, k=k: lord_(c, f, k), *C) for n, c, f, k in P], 3, (640, 520)); clean()
    lord_('Bath_Loop', 16, 3); buggy(6.6, -4.2, -52); [surfer(w, 'Cheer', 5 + 6 * i, at(x, y, a), 'hand.R' if i % 2 else False) for i, (w, x, y, a) in enumerate((('kip', -6.6, -1.2, 40), ('luna', -7.8, 1.6, 50), ('bo', 6.2, 4, -30), ('june', -5, 4.2, 20)))]; shoot('ending', (-3.5, -21, 5.2), (.4, 0, 2.6), 40)


def tower_moves():
    def hunk():
        R = at(0, 0, 62)
        obs = load('lifeguard-tower/lifeguards.blend', 'guards', lambda n: n.startswith('Hunk')); arm = next(o for o in obs if o.type == 'ARMATURE')
        if not any(a.name.startswith('Hunk_Wrestle') for a in D.actions):
            with D.libraries.load(ART + '/lifeguard-tower/lifeguards.blend') as (x, y): y.actions = ['Hunk_Wrestle']
        lord_('Wrestled', 48, 1, R); act_on(arm, 'Hunk_Wrestle', 48); freeze([o for o in obs if o.name.endswith('LOD0')], R @ at(0, -7.5, 180) @ arm.matrix_world.inverted())
    def globe():
        lord_('Souvenir', 60, 0); obs = load('merged-towers/snow-globe/snow-globe.blend', 'globe', lambda n: n.startswith('SurferGlobe')); a = next(o for o in SRC['lord'] if o.type == 'ARMATURE'); c = V(lord.POINTS['Point_Globe'][1]); freeze(obs, bone('claw_L') @ a.data.bones['claw_L'].matrix_local.inverted() @ Matrix.Translation(c + V((0, 0, -1.2))) @ Matrix.Scale(1.45, 4))
    C = ((-9, -38, 8), (0, 0, 5.4), 56); F = ((-8, -30, 9.5), (0, 0, 6.2), 56)
    sheet('towers', [('SOUVENIR', globe, *F), ('WASH', lambda: lord_('Wash', 44, 0), *F), ('REFUSE', lambda: lord_('Refuse', 28, 0), *F), ('WRESTLED', hunk, (-4, -37, 8), (1.6, -1, 4.6), 52)], 2, (900, 720))
def props():
    butter(0, 3.2, 1, 0); prop('Thermidor_Band', at(3.6, -3.6, 20, .5)); prop('Thermidor_Tray', at(-3.6, -4.4, 20, 0, 2.2)); prop('Thermidor_BowTie', at(1.0, -4.6, 0, .6, 3) @ tilt(-20)); surfer('finn', 'Run', 4, at(-6.6, -2.6, 24), 'hand.R'); surfer('june', 'Idle', 10, at(-1.4, -3.2, 6), 'hand.R'); shoot('props', (-1, -16, 6.0), (-.5, -.6, .7), 36)
def versions(): sheet('versions', [('CLOSE', lambda: lord_('Roll', 1, 0), (-9, -36, 8), (0, 0, 5.4), 66), ('FROM 35 M', lambda: lord_('Roll', 1, 0, lod=1), (-9, -36, 8), (0, 0, 5.4), 66), ('FROM 80 M', lambda: lord_('Roll', 1, 0, lod=2), (-9, -36, 8), (0, 0, 5.4), 66)], 3, (640, 640))
PICTURES = dict(size=size, hero=hero, driver=driver, face=face, back=back, belly=belly, damage=damage, moves=moving, ending=ending, towers=tower_moves, props=props, versions=versions)
