"""python check.py        measures the finished boat house, see ../check.py. The test drives need numba"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(HERE,'..'));sys.dont_write_bytecode=True
import importlib.util as iu
s=iu.spec_from_file_location('pieces_check',os.path.join(HERE,'../check.py'));c=iu.module_from_spec(s);s.loader.exec_module(c);np=c.np;V=c.V
S=c.run('boat-house','boat-house',{'Boat House':(18000,(14,10.5,8))},['Boat House Solid']);P=S['Boat House'];Q=S['Boat House Solid'];a,b=c.tree(*P),c.tree(*Q)
c.lane(a,b,[(x,y) for x in np.arange(-3.9,3.91,.3) for y in np.arange(-4.9,4.99,.1)],width=(np.arange(-5,4.9,.25),7.),slope=28)
c.near(P,Q,.75)                                                            # the counter with the frog
c.car('Boat House',Q,[('up the ramp',[(x,45,-90) for x in np.linspace(-2.8,2.8,15)],0),('up the ramp at an angle',[(x+40*np.sin(np.radians(t)),4+40*np.cos(np.radians(t)),-90-t) for x in np.linspace(-1.5,1.5,7) for t in (-10,10)],0),('against the front',[(x,-45,90) for x in np.linspace(-6,6,13)],13),('against the sides',[(s*45,y,180 if s>0 else 0) for s in (-1,1) for y in np.linspace(-4,-.5,8)],16)]);c.done()
