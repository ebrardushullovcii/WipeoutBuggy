import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());exec(open(SRC+'/singer.py').read());ARGS=['count']
for l in('coast','desert','dam'):
 start(l);print('RESULT',l,[tris(singer(d)) for d in range(4)])
