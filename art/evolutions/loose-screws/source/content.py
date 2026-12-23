"""What goes into loose-screws.blend, for package.py."""
exec(open(HERE + '/round_saw.py', encoding='utf8').read())
SET = 'loose-screws'
SHARP = ('dizzy', 'backsoon')
LODS = {'RoundSaw_Mesh': (.36, .13), 'SawHub_Mesh': (.45, .2)}
KEEP = ('bolt',)
CONTENT = (('The round saw', round_saw, (0, 0, 0)), ('What stays on the wheel', saw_hub, (3, 0, 0)))
SHOWN = ('Round_Cut', 'Hub_Wait')        # what the file shows when it is opened
