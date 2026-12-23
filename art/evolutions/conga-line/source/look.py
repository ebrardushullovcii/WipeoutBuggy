"""Quick check pictures, all views side by side: python look.py <columns> clip:frame:azimuth:height:x,y,z:size[:object+object] ... -> work/look.png"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'bandleader.py'), encoding='utf8').read())
begin(); collection('Look'); bandleader(); plume().location = (3, 0, 0)
exec(open(os.path.join(HERE, 'sheet.py'), encoding='utf8').read())
sheet(int(sys.argv[1]), sys.argv[2:], WORK + '/look.png')
