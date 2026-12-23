"""What both pictures on the coast map share: the car with the held springboard, the arc, the ring and the column of light. Run by the scene files."""
import json
SPRING, AIM = HOME + '/springboard.blend', HOME + '/aim.blend'
GRAN, BAG = AR + '/road-items/grandpas-nap.blend', AR + '/road-items/nanas-handbag.blend'
HIM = ('Grandpa_Mesh', 'Grandpa_Chair', 'Grandpa_Parasol', 'Grandpa_Paper')
PLACE = json.load(open(HOME + '/places.json'))['cars']['hero-buggy']


def board(clip_, f):
    """The springboard on the car. Gives back where the item sits."""
    M = CM @ Matrix.Translation(PLACE['at'])
    place(still(SPRING, 'Springboard_Mesh', clip_, f), M)
    place(still(SPRING, 'Springboard_Bars'), M @ Matrix.Diagonal((PLACE['bars_scale_x'], 1, 1, 1)))
    L = lib(SPRING); rig = L['Springboard_Rig']
    for t_ in rig.animation_data.nla_tracks: t_.mute = t_.name != clip_
    LAB.frame_set(f); dg = LAB.view_layers[0].depsgraph
    r = rig
    while r.parent: r = r.parent
    return M @ r.matrix_world.inverted() @ L['Item_Spot'].evaluated_get(dg).matrix_world


def item(meshes, file, clip_, f, M, size=1.):
    for n in meshes: place(still(file, n, clip_, f), M @ Matrix.Scale(size, 4))


def marks(start, goal, radius, top, red=False, column=True, arc=0.):
    """The arc from the board to the goal, the ring round it, the mark in the middle and the column of light."""
    good, white = ('Aim_Float_No', 'Aim_Float_White') if red else ('Aim_Float', 'Aim_Float_White')
    flat = (goal - start).length; n = max(6, round(flat * 1.12 / .7))
    def at_(t): return start.lerp(goal, t) + Z * (4 * top * t * (1 - t))
    for i in range(2, n):
        if i / n < arc: continue                            # the part he has already flown
        p, d = at_(i / n), (at_(min(1, i / n + .01)) - at_(i / n - .01)).normalized()
        place(still(AIM, white if i % 4 == 0 else good), Matrix.Translation(p) @ d.to_track_quat('-Y', 'Z').to_matrix().to_4x4())
    n = max(12, round(tau * radius / .55))
    def rim(i):
        a = tau * i / n; x_, y_ = goal.x + radius * math.cos(a), goal.y + radius * math.sin(a); return V((x_, y_, height(x_, y_) + .17))
    for i in range(n):
        p, d = rim(i), rim(i + 1) - rim(i - 1)
        place(still(AIM, white if i % 4 == 0 else good), Matrix.Translation(p) @ d.normalized().to_track_quat('-Y', 'Z').to_matrix().to_4x4())
    place(still(AIM, 'Aim_Mark_No' if red else 'Aim_Mark'), facing(goal + Z * .05, CAM))
    if column: place(still(AIM, 'Aim_Column'), Matrix.Translation(goal))
