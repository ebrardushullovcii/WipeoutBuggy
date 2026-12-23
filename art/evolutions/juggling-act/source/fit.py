"""Do the evolved car parts fit wherever the finished ones do? python fit.py
Sweeps every weapon part through its clips with the code of more-weapons/source/places.py, once with the finished octopus, kennel and chum bucket
and once with the evolved ones, and lists what each one touches."""
import os

ACTS = os.path.dirname(os.path.abspath(__file__)); ART_ = os.path.normpath(os.path.join(ACTS, '..', '..', '..')); MORE = os.path.join(ART_, 'more-weapons', 'source')
code = open(os.path.join(MORE, 'places.py'), encoding='utf8').read()
code = code[:code.index('BIT={k:1<<i')]                                         # without the search through all sets
code = code.replace("def tris_of(", '''
SIZE={('Juggler',0):.92,('Juggler',1):.92,('Juggler',2):.8}      # the sizes from the README
NEW={'Octopus':'Juggler','Kennel':'Kennel_Wrapped','ChumBucket':'ChumBucket_Flowery'}
for old,new in NEW.items():PARTS[new]=dict(PARTS[old],root='Juggler' if new=='Juggler' else PARTS[old]['root'])
FILES={**FILES,'evolutions/juggling-act/juggling-act.blend':['Juggler'],'evolutions/../more-weapons/harpoon-chain.blend':['Kennel_Wrapped'],'evolutions/../weapons-and-items/weapons.blend':['ChumBucket_Flowery']}
_load=load
def load(path,keep=lambda n:True):
 o=_load(path,keep)
 for mark,file,mesh,parent in (('evolutions/../more','gift-wrap/gift-wrap','Kennel_Bow_Mesh','Kennel_Turn'),('evolutions/../weapons','synchronised-sharks/synchronised-sharks','ChumBucket_Flowers_Mesh','ChumBucket')):
  if mark in path:
   b=_load(ART+'/evolutions/%s.blend'%file,lambda n:n==mesh)[0];b.parent=bpy.data.objects[parent];b.matrix_parent_inverse=I4.copy();b.location=(0,0,0)
 return o
def tris_of(''', 1).replace("MEM=ROOT+'/work/sweeps'", "MEM=%r" % os.path.join(ACTS, '..', 'work', 'sweeps'))
code = code.replace('NODE[n,i]=place(v,f,q)', 'NODE[n,i]=place([p*SIZE.get((n,i),1) for p in v],f,q)')
code = code.replace("h=hashlib.md5(open(ART+'/'+path,'rb').read()+", "h=hashlib.md5(open(ART+'/'+path,'rb').read()+b''.join(open(ART+'/evolutions/'+q+'.blend','rb').read() for q in('gift-wrap/gift-wrap','synchronised-sharks/synchronised-sharks') if 'evolutions' in path)+")
code = code.replace("print('RESULT %-10s", "k[0] in (*NEW,*NEW.values()) and print('RESULT %-10s")
exec(compile(code, 'places', 'exec'), {'__file__': os.path.join(MORE, 'places.py'), '__name__': 'fit'})
