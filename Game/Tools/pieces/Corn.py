"""The corn field's own models. art/map-corn/pieces/README.md says what each one is, docs/map-pieces.md how this list works."""
PIECES = {
    'map-corn/pieces/corn-pieces': dict(
        # The Harvest
        Combine=dict(root='Combine_Rig'), Combine_Wheel={}, Combine_Leg={}, Car_Bale={}, Hay_Bale={},
        # Crop circles
        Critics=dict(root='Critics_Rig', spots=['card_A', 'card_B', 'card_C']), Farm_Board={},
        # King Kelvin helps the scarecrow, only to look at
        Kelvin_Job=dict(root='Kelvin_Job_Rig'),
        # Animals, only to look at
        **{n: dict(root=n + '_Rig') for n in ('Crow', 'Hen', 'Pig')},
        **{f'Critics_Card_{n}': dict(shadow=0) for n in range(1, 11)}),
}
HATS = {'map-corn/hats/corn-hats': {f'Hat_{n}': dict(root=f'Hat_{n}_Rig') for n in ('TinFoil', 'HensNest', 'HayBale')}}
LOOPS = r'^(Combine_Drive|Critics_Look|Critics_Hold|Crow_Sit|Crow_Fly|Hen_Peck|Hen_Run|Pig_Sun|Pig_Run|Kelvin_Work)$'
