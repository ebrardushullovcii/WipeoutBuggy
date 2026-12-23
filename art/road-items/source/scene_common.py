"""What all scenes of the road items share: the files, and surfers in chosen places. Run by the scene files."""
NB, GN, TUG = HOME + '/nanas-handbag.blend', HOME + '/grandpas-nap.blend', HOME + '/surfer-tug.blend'
with D.libraries.load(TUG) as (x, y): y.actions = ['Surfer_Tug']
look('kip', 'Run', 1)                                   # fills the list of clips
_ac['Surfer_Tug'] = y.actions[0]
q = random.Random(3)


def piece(file, meshes, clip_, f, M):
    """A frozen piece of ours. meshes is a tuple of names."""
    for n in meshes: place(still(file, n, clip_, f), M)


def ring_of(M, spots, clip_, seed=1):
    """Surfers around a piece. spots: (angle, distance) seen from above, 0 is its front. They all face the middle."""
    c = M.translation; yaw = M.to_euler().z; r = random.Random(seed)
    for a, d in spots:
        w = yaw + radians(a); v = V((math.sin(w), -math.cos(w), 0)); g = on(c.x + v.x * d, c.y + v.y * d)
        f = 1 + r.randrange(24) if clip_ == 'Surfer_Tug' else 1 + r.randrange(45)
        kid(Matrix.Translation(g) @ Matrix.Rotation(w + pi, 4, 'Z'), clip_, f)


def outline(a, half_x=1.62, half_y=.90):
    """Distance from the middle of the big bag to its edge, in the direction a (degrees)."""
    s_, c_ = abs(math.sin(radians(a))), abs(math.cos(radians(a)))
    return 1 / ((s_ / half_x) ** 4 + (c_ / half_y) ** 4) ** .25


BAG_MESH, STUFF_MESH = ('HandbagBig_Mesh',), ('HandbagBig_Mesh', 'HandbagBig_Stuff')
HIM = ('Grandpa_Mesh', 'Grandpa_Chair', 'Grandpa_Parasol', 'Grandpa_Paper', 'Grandpa_Zzz', 'Grandpa_Shout', 'Grandpa_Grumble')
