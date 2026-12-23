"""What each music file is for. Loudness and length are measured."""

def _t(name, use, loop, tempo, note):
    return dict(name=name, use=use, loop=loop, tempo=tempo, note=note)


TRACKS = [
    _t("music_battle_1_groove", "Battle, layer 1: bass, muted guitar, soft drums. On from the start of a wave.", True, "160, E minor", "48 bars. Start all five layers on the same sample"),
    _t("music_battle_2_drive", "Battle, layer 2: the full surf beat, ringing chords, claps.", True, "160, E minor", "On when the fight gets going"),
    _t("music_battle_3_tune", "Battle, layer 3: the guitar tune.", True, "160, E minor", "On when it gets busy"),
    _t("music_battle_4_wild", "Battle, layer 4: fast picking, organ, rolling toms.", True, "160, E minor", "On for the wildest part and the last rush"),
    _t("music_battle_5_boss", "Battle, extra layer while a boss is there: shell horns, giant drums, a grumpy choir.", True, "160, E minor", "Runs along silently from the start, like the others. On with the bar after the entrance, off over 3 s when the boss is beaten. Keep layers 1 to 3 on"),
    _t("music_redwater_1_groove", "Redwater, layer 1: a galloping bass, coconut hooves, a jaw harp.", True, "160, E with an F", "Same rules as music_battle_1_groove, only on the second map"),
    _t("music_redwater_2_drive", "Redwater, layer 2: drums like a small steam train, ringing chords, claps.", True, "160, E with an F", "Like music_battle_2_drive"),
    _t("music_redwater_3_tune", "Redwater, layer 3: the guitar, and somebody whistling.", True, "160, E with an F", "Like music_battle_3_tune"),
    _t("music_redwater_4_wild", "Redwater, layer 4: fast picking, organ, castanets.", True, "160, E with an F", "Like music_battle_4_wild"),
    _t("music_redwater_5_boss", "Redwater, extra layer while a boss is there: shell horns, giant drums, an anvil, the grumpy choir.", True, "160, E with an F", "Like music_battle_5_boss"),
    _t("music_dam_1_groove", "The giant dam, layer 1: a bass walking down the stairs, a harpsichord made of guitar strings, and drops falling in a concrete hall.", True, "160, E minor", "Same rules as music_battle_1_groove, only on the third map"),
    _t("music_dam_2_drive", "The giant dam, layer 2: the surf beat with a guard of honour, kettle drums, polite applause.", True, "160, E minor", "Like music_battle_2_drive"),
    _t("music_dam_3_tune", "The giant dam, layer 3: a tune that struts. In the middle the title theme peeks through, with two recorders.", True, "160, E minor", "Like music_battle_3_tune"),
    _t("music_dam_4_wild", "The giant dam, layer 4: the harpsichord goes wild, organ, rolling toms.", True, "160, E minor", "Like music_battle_4_wild"),
    _t("music_dam_5_boss", "The giant dam, extra layer while a boss is there: shell horns, big kettle drums, and a court that says 'aah' because it has to.", True, "160, E minor", "Like music_battle_5_boss. For King Kelvin it stays on until he falls"),
    _t("music_build", "The building view and the time between waves.", True, "80, G major", "24 slow bars, exactly as long as the battle layers, on the same beat and scale"),
    _t("music_title", "The title screen, the garage and picking a map.", True, "128, G major", "32 bars. Starts light and grows, so it can begin at any time"),
    _t("music_race", "Races.", True, "180, A minor", "48 bars. Start it 3.0 s into race_countdown, on the same sample as GO. With race_final_loop raise the pitch of both to 1.03 over 2 s"),
    _t("music_ride", "The last ride on the golden board, after King Kelvin is beaten.", False, "178, G major", "Exactly 34.0 s. Start it on second 7.6 of the finale, when the foam clears. It holds its breath from 31.0 s, when the car leaves the dam, and the last chord is at 32.01 s, right after camera_click. Then music_win"),
    _t("music_win", "All waves cleared.", False, "160, G major", "Then beach_loop, or music_build after 2 s"),
    _t("music_lose", "Tank burst or buggy wrecked.", False, "100, E minor", "After tank_burst or car_wrecked, see there"),
]
LAYERS = {"battle": ["music_battle_1_groove", "music_battle_2_drive", "music_battle_3_tune", "music_battle_4_wild", "music_battle_5_boss"],
          "redwater": [f"music_redwater_{k}" for k in ("1_groove", "2_drive", "3_tune", "4_wild", "5_boss")],
          "dam": [f"music_dam_{k}" for k in ("1_groove", "2_drive", "3_tune", "4_wild", "5_boss")]}
LABELS = {"battle": ["Battle music", "Groove", "Drive", "Tune", "Wild", "Boss"], "redwater": ["Redwater's battle music", "Groove", "Drive", "Tune", "Wild", "Boss"],
          "dam": ["The giant dam's battle music", "Groove", "Drive", "Tune", "Wild", "Boss"]}
DEMOS = [
    dict(file="demo/demo_newcomers.wav", title="A late wave on the giant dam, with everything new",
         text="New. Nana is at the wheel. Rubber surfers (7 s), a leader and his chest (13 s), the chain with its can-can (22 s), Big Phony's bag (18 to 34 s), Grandpa (34 s), the tough ones with their pots (30 s), Frankenfridge (41 s), and a belly flop with three judges (47 s)."),
    dict(file="demo/demo_drivers.wav", title="The ten drivers, with your eyes closed",
         text="New. Five seconds each: at the wheel, in the air, a hit, a win. Nana Nitro (0 s), Big Tuna (5 s), DJ Coconut (10 s), Captain Crumbs (15 s), Pinchy (20 s), Professor Puddle (25 s), Tina Torque (30 s), Lucky Lou (35 s), Sir Floats (40 s), Kevin (45 s)."),
    dict(file="demo/demo_dam.wav", title="The giant dam's battle music",
         text="New. The lake in autumn first, then the layers: groove (4 s), drive (10 s), the tune (16 s) with the title theme peeking through (28 s), wild (40 s), and the boss layer (52 s)."),
    dict(file="demo/demo_evolutions.wav", title="The first ten mini evolutions",
         text="The jingle, then every trick for about five seconds: Dinosaur Boots (2 s), Angry Palm (7 s), Joyride (12 s), Walkabout (17 s), Finders Keepers (22 s), Wobbly Tower (27 s), Frying Pan (32 s), Walkies (37 s), Sticky Ball (42 s) and Dizzy Board (47 s)."),
    dict(file="demo/demo_finale.wav", title="The finale of the giant dam",
         text="First the lake falls: the horn, a sip through a straw, and a burp (16 s). Then the end of the fight. The king is beaten at 21 s, his wave breaks at 28 s, and you ride it to the postcard at 61 s. Listen for the guard, who sleeps through all of it."),
    dict(file="demo/demo_new.wav", title="The new sounds in one minute",
         text="A round starts, then the new towers (11 s), the last weapons (20 s), the Dance floor and the Kraken (33 s), the Golden Duck (42 s) and King Kelvin, who arrives at 51 s and doesn't stay long."),
    dict(file="demo/demo_redwater.wav", title="Redwater, the desert's battle music",
         text="Hot wind first, then the layers: groove (4 s), drive (10 s), the guitar (16 s) and the whistler (28 s), wild (40 s), and the boss layer (52 s)."),
    dict(file="demo/demo_jingle.wav", title="The ice cream truck's jingle",
         text="First alone, from 24 s on with the battle music. The tune comes back every 6 s in other clothes: organ, music box, waffles, two voices, a duck."),
    dict(file="demo/demo_cars.wav", title="Five cars, the same short drive",
         text="The buggy, then the monster truck (14 s), the motorcycle (27 s), the tow truck (41 s) and the ice cream truck (55 s). Each one waits, drives through three gears, boosts, jumps, lands and stops."),
    dict(file="demo/demo_race_start.wav", title="The start of a race",
         text="3, 2, 1, GO into the music. Then a flamingo kart gets bumped, a rocket surfboard flies off, a shark boat comes up from behind on the right, and a bridge lands on two racers."),
    dict(file="demo/demo_late_wave_2.wav", title="A late wave with a tower in trouble",
         text="The bell on the right at 20 s says that breakers are smashing a tower on the far side. It is knocked out at 27 s, you park next to it at 36 s. A chest calls at 32 s and leaves at 48 s. Sharks, freezer and fan are the lifted ones."),
    dict(file="demo/demo_late_wave.wav", title="A late wave: six weapons, four towers and Tiny",
         text="The previous one, before the quiet sounds were lifted. Personal wave, whale, beach ball, ducks, sharks and tuba. Riptide, Brain Freeze, Gusto and Livewire. The goose comes from behind on the right after 7 s, Tiny after 15 s."),
    dict(file="demo/demo_wave.wav", title="One wave, start to finish",
         text="The approved one. Start signal, a growing fight, all-clear. The engine is the one from the game, and every limit from the README applies."),
]
