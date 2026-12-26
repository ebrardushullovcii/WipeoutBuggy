"""What only UNSINKABLE 7 shows. docs/map-pieces.md explains the lists, the art is in art/map-ship/pieces."""
PIECES = {
    # The ice cube with nought to four cracks, what is frozen inside, what is left of it in the closed pool, and what slides over the deck
    'map-ship/pieces/ice-cube/ice-cube': dict(**{f'Ice_Cube_{i}': {} for i in range(5)}, Ice_Inside=dict(shadow=0), Lounger_Aqua={}, Lounger_Coral={}, Loose_Ball={}, Pool_Melt=dict(shadow=0)),
    # Who else is on board, only to look at: the band on its lifeboat, the buffet and its queue, two curlers, the cube's umbrella and the flap of the counter on the funnel
    'map-ship/pieces/company/company': dict(Quartet={}, Buffet={}, Queue_Sign=dict(shadow=0), **{f'Guest_{n}': {} for n in ('Robe', 'Ring', 'Hat', 'Camera')}, Sweeper={}, Ice_Umbrella={}, Counter_Flap=dict(shadow=0)),
    # Penguins on holiday, pelicans who help themselves at the buffet, and dolphins dressed for dinner
    'map-ship/animals/ship-animals': dict(Penguin={}, Pelican={}, Dolphin=dict(shadow=0)),
}
HATS = {'map-ship/ship-hats/ship-hats': dict(Hat_CocktailGlass={}, Hat_Cloche={}, Hat_SleepyPenguin={})}
LOOPS = r'Waltz|Presto|Wait|Step|Mind|Sweep|_(Idle|Walk|Slide|Fly|Glide|Leap)$'  # clips that go round
