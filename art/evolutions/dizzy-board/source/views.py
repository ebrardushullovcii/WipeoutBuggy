"""What studio.py shows. name: (what stands there, azimuth, height, target or None for the middle, size of the view in metres, width : height)"""
OWN, WEAPONS = ROOT + '/dizzy-board.blend', ART + '/weapons-and-items/weapons.blend'


def board(clip_, frame_, M=I4, mesh='DizzyBoard_Mesh'):
    return show(OWN, mesh, clip_, frame_, M)


def hovering(M=I4, clip_='Dizzy_Hover', frame_=4, wind=True):
    """Over his wind, with his face turned up to the camera."""
    obs = [board(clip_, frame_, M @ T((0, 0, 3.0), (48, 0, 0)))]
    if not wind: return obs
    return obs + [show(OWN, 'DizzyWind_Mesh', 'Wind_Blow', 4, M)] + [surfer('Surfer_BlownAway', 1 + 5 * i, l, M @ T((r * sin(radians(a)), -r * cos(radians(a)), z), (0, 0, a + d)))
                                                                     for i, (l, a, r, z, d) in enumerate((('kip', 74, 5.0, 2.0, 40), ('june', -68, 5.1, 2.6, -40), ('coco', -128, 5.0, 1.8, 60), ('finn', 138, 5.0, 3.2, -60)))]


def versus():
    label('LEVEL 5', (-3.6, -2.6, .02), .50, 0); label('DIZZY BOARD', (2.6, -2.6, .02), .50, 0)
    old = show(WEAPONS, 'Boomerang', M=T((-3.6, 0, 2.2), (60, 0, 0), 2.3 / 1.05))
    return [old, board('Dizzy_Hover', 4, T((2.6, 0, 2.4), (60, 0, 0)))]


VIEWS = {
    'dizzy-board': (hovering, 0, 16, None, None, 1.3),
    'propeller': (lambda: [board('Dizzy_Hover', 4, T((0, 0, 3), (78, 0, 0)))], 14, 8, None, None, 1.1),
    'dizzy': (lambda: [board('Dizzy_Sick', 5, T((0, 0, 3), (78, 0, 0)))], -14, 8, None, None, 1.1),
    'folded': (lambda: [board('Dizzy_Fly', 1, T((0, 0, 3), (78, 0, 0)))], 0, 8, None, None, 1.4),
    'coming-home': (lambda: [board('Dizzy_Home', 8, T((0, 0, 3), (74, 0, 0)))], 10, 8, None, None, 1.2),
    'level-5-and-dizzy-board': (versus, 0, 8, (-.5, 0, 2.05), 12.4, 1.75),
}
