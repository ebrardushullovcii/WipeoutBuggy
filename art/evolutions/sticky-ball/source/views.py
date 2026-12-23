"""What studio.py shows. name: (what stands there, azimuth, height, target or None for the middle, size of the view in metres, width : height)"""
OWN, WEAPONS = ROOT + '/sticky-ball.blend', ART + '/weapons-and-items/weapons.blend'
LOOKS = ('kip', 'coco', 'finn', 'luna', 'bo', 'june')
HOW = ('Feet', 'Head', 'Feet', 'Back', 'Feet', 'Back', 'Feet', 'Head', 'Back', 'Feet', 'Back', 'Feet', 'Head', 'Feet')
TO_SURFER = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).transposed().to_4x4()        # bone axes -> surfer axes. The game needs the same turn


def ball(clip_='Sticky_Roll', frame_=1, M=I4, full=14, beat=0):
    """The ball with surfers on his places, always at their own size."""
    M = M @ Matrix.Translation((0, 0, 2.0)); obs = [show(OWN, 'StickyBall_Mesh', clip_, frame_, M)]; rig = objects_of(OWN)['StickyBall_Rig']
    e = rig.evaluated_get(bpy.context.evaluated_depsgraph_get()); spots = [e.pose.bones['stick_%02d' % (i + 1)].matrix.normalized() @ TO_SURFER for i in range(full)]
    return obs + [surfer('Surfer_Stuck' + HOW[i], 1 + i * 7 + beat, LOOKS[(i * 5 + i // 6) % 6], M @ B_) for i, B_ in enumerate(spots)]


def level5(M):
    """The finished beach ball at the size it has at level 5."""
    return show(WEAPONS, 'BeachBall_Ball', M=M @ Matrix.Translation((0, 0, 1.6)) @ Matrix.Scale(3.2, 4))


def versus():
    label('LEVEL 5', (-4.3, -2.9, .02), .62, 0); label('STICKY BALL', (2.6, -2.9, .02), .62, 0)
    return [level5(Matrix.Translation((-4.3, 0, 0)) @ rot('Z', 14))] + ball('Sticky_Roll', 30, Matrix.Translation((2.6, 0, 0)) @ rot('Z', -10))


def stuck():
    return [surfer('Surfer_StuckFeet', 4, 'coco', T((-1.7, 0, 0), (0, 0, 14))), surfer('Surfer_StuckBack', 9, 'finn', T((0, .7, .5), (52, 0, 0))), surfer('Surfer_StuckHead', 6, 'june', T((1.6, 0, .82), (0, 0, -20)))]


VIEWS = {
    'sticky-ball': (lambda: ball('Sticky_Roll', 30), 14, 10, None, None, 1.15),
    'rolling': (lambda: ball('Sticky_Roll', 15), 28, 14, None, None, 1.15),
    'full': (lambda: ball('Sticky_Full', 25), 10, 9, None, None, 1.15),
    'burst': (lambda: [show(OWN, 'GumBurst_Mesh', 'Gum_Burst', 8)], 14, 16, None, None, 1.4),
    'after-the-burst': (lambda: [show(OWN, 'GumBurst_Mesh', 'Gum_Burst', 27)], 10, 38, (0, -.1, .1), 7.4, 1.4),
    'pump': (lambda: [show(WEAPONS, 'BeachBlaster_Body'), show(WEAPONS, 'BeachBlaster_Plunger', M=T((-.31, 0, .40))), show(OWN, 'BlasterGum_Mesh'), show(OWN, 'StickyBall_Mesh', 'Sticky_Roll', 1, T((0, 0, .90), (0, 0, 0), .15))], 24, 14, None, None, 1),
    'level-5-and-sticky-ball': (versus, 0, 11, (.1, 0, 2.6), 16.5, 1.75),
}
