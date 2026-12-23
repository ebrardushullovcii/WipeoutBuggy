"""Where the 16 surfers trail behind the truck: rows that widen, nobody straight behind anybody close. (x, y) on flat ground, truck space."""
ROWS = ((5.4, (-1.0, 1.0)), (7.0, (-2.1, 0, 2.1)), (8.7, (-3.0, -1.0, 1.0, 3.0)), (10.5, (-2.1, 0, 2.1)), (12.2, (-3.0, -1.0, 1.0, 3.0)))
TRAIL = [(x, y) for y, xs in ROWS for x in sorted(xs, key=lambda v: (abs(v), v))]
assert len(TRAIL) == 16
