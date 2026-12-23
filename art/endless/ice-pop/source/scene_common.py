"""What both scenes of the ice pop share: the files, and surfers frozen into one. Run by the scene files."""
KIDS, BITS = HOME + '/surfer-ice-pop.blend', HOME + '/ice-pop.blend'
with D.libraries.load(KIDS) as (x, y): y.actions = [n for n in x.actions if n.startswith('Surfer_IcePop')]
look('kip', 'Run', 1)                                   # fills the list of clips
for a_ in y.actions: _ac[a_.name.split('.')[0]] = a_
FLAV = ('Tropical', 'Melon', 'Lagoon')
_cold = {}


def cold(me):
    """The finished frozen face. Its picture is made by art/surfers/faces/source/swap.py and copied to work/coast-1.png."""
    path = HOME + '/work/coast-1.png'
    if not os.path.exists(path): return me
    if me.name not in _cold:
        q = me.copy(); _cold[me.name] = q
        for k, m in enumerate(q.materials):
            m = m.copy(); q.materials[k] = m
            for t in m.node_tree.nodes:
                if t.type == 'TEX_IMAGE' and t.image and t.image.size[0] == 4096 and t.image.colorspace_settings.name == 'sRGB': t.image = D.images.load(path, check_existing=True)
    return _cold[me.name]


def popsicle(M, who, flavour, clip_='Surfer_IcePop', f=1):
    place(cold(look(who, clip_, f, 0, False)), M); place(still(KIDS, 'Extra_IcePop_' + flavour, clip_, f), M)
