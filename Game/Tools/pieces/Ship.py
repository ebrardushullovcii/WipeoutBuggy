"""What only UNSINKABLE 7 shows. docs/map-pieces.md explains the lists, the art is in art/map-ship/pieces."""
PIECES = {
    # The ice cube with nought to four cracks, what is frozen inside, what is left of it in the closed pool, and what slides over the deck
    'map-ship/pieces/ice-cube/ice-cube': dict(**{f'Ice_Cube_{i}': {} for i in range(5)}, Ice_Inside=dict(shadow=0), Lounger_Aqua={}, Lounger_Coral={}, Loose_Ball={}, Pool_Melt=dict(shadow=0)),
}
