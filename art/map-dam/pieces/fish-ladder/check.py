"""python check.py        measures the finished fish ladder, see ../check.py. The test drives need numba"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(HERE,'..'));sys.dont_write_bytecode=True
import importlib.util as iu
s=iu.spec_from_file_location('pieces_check',os.path.join(HERE,'../check.py'));c=iu.module_from_spec(s);s.loader.exec_module(c);np=c.np
S=c.run('fish-ladder','fish-ladder',{'Fish Ladder':(18000,(8,18,6))},['Fish Ladder Solid']);P=S['Fish Ladder'];Q=S['Fish Ladder Solid'];a,b=c.tree(*P),c.tree(*Q)
c.lane(a,b,[(x,y) for x in np.arange(-3.9,3.05,.3) for y in np.arange(-7.85,8.79,.05)],width=(np.arange(-7.8,8.8,.25),7.),slope=28,paint=(-.17,.09),middle=-.45)       # the steps go up and down around a flat ramp
c.near(P,Q,.95);R=lambda t:[(x+40*np.sin(np.radians(t)),7+40*np.cos(np.radians(t)),-90-t) for x in np.linspace(-2,1,7)]
c.car('Fish Ladder',Q,[('up the steps',[(x,48,-90) for x in np.linspace(-2.9,2.,15)],0),('up the steps at an angle',R(-6)+R(6),None),('against the front',[(x,-48,90) for x in np.linspace(-3,3,13)],13),('against the sides',[(s*45,y,180 if s>0 else 0) for s in (-1,1) for y in np.linspace(-7,-2,8)],16)]);c.done()
