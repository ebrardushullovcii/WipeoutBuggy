# Reads the tools of ../../new-enemies/source and never changes them. exec this file: it needs the caller's globals.
import os,sys
SRC=os.path.dirname(os.path.abspath(__file__));THEIRS=os.path.normpath(os.path.join(SRC,'../../new-enemies/source'))
def borrow(name,*swaps):
 t=open(os.path.join(THEIRS,name),encoding='utf8').read()
 for a,b in swaps:assert t.count(a)==1,(name,a,t.count(a));t=t.replace(a,b)
 return compile(t,name,'exec')
exec(borrow('kit.py',("i=bpy.data.images.load(SRC+'/maps/'+n+'.png',check_existing=True)","i=bpy.data.images.load(SRC+'/maps/'+n.replace('_ORM','_Dam_ORM')+'.png',check_existing=True)")))
exec(borrow('people.py'))
exec(open(os.path.join(SRC,'dam_people.py'),encoding='utf8').read())
