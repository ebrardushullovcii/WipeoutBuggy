"""What the scenes of the goat share. Run by the scene files."""
GOAT, GRAN = HOME + '/angry-goat.blend', HOME + '/../road-items/grandpas-nap.blend'
q = random.Random(3)
HIM = ('Goat_Mesh', 'Goat_Towel')
SLEEPER = ('Grandpa_Mesh', 'Grandpa_Chair', 'Grandpa_Parasol', 'Grandpa_Paper', 'Grandpa_Zzz')


def piece(file, meshes, clip_, f, M):
    for n in meshes: place(still(file, n, clip_, f), M)


def star_at(p, size=1.):
    """The yellow star, turned to the camera."""
    place(still(GOAT, 'Goat_Star_Mesh'), facing(p, CAM) @ Matrix.Scale(size, 4))
