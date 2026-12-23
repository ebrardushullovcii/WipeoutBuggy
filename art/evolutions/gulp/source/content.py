"""What goes into gulp.blend, for package.py."""
exec(open(HERE + '/gulp_flamingo.py', encoding='utf8').read())
SET = 'gulp'
SHARP = ('eyemad', 'eye', 'eat', 'bib')
LODS = {'Gulp_Mesh': (.36, .13), 'Gulp_HitchArms': (.5, .25), 'GulpNeck_Mesh': (.36, .13), 'BurpBlast_Mesh': (.4, .16), 'BurpWord_Mesh': (.9, .7), **{'Gulp_Head_%d' % i: (.36, .14) for i in (1, 2, 3)}}
KEEP = ('jaw', 'jaw1', 'jaw2', 'jaw3')
CONTENT = (('Gulp, for the car', gulp, (0, 0, 0)), ('The neck that swallows', gulp_neck, (3, 3, .4)), ('Burp', burp_blast, (7, 3, 1)), ('Burp, the word', burp_word, (12, 0, .5)))
SHOWN = ('Gulp_Idle_5', 'GulpNeck_Hover', 'Burp_Blast', 'Burp_Word')        # what the file shows when it is opened
