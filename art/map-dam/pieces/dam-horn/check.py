"""python check.py        measures the finished horn, see ../check.py"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));sys.dont_write_bytecode=True
import importlib.util as iu
s=iu.spec_from_file_location('pieces_check',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../check.py'));c=iu.module_from_spec(s);s.loader.exec_module(c);np=c.np
S=c.run('dam-horn','dam-horn',{'Dam Horn':(12000,(6,9,6))},['Dam Horn Solid'],{'Dam Horn','Dam Horn Solid'},origin='bracket');P=S['Dam Horn'][0];Q=S['Dam Horn Solid'][0]
c.ok('nothing reaches over the road: all of it is outside the side of the bridge',max(P[:,1].max(),Q[:,1].max())<=.011,round(P[:,1].max(),3))
c.ok('the solid shape is as big as the horn',all(abs(np.r_[P.min(0),P.max(0)]-np.r_[Q.min(0),Q.max(0)])<.45),np.round(np.r_[P.min(0)-Q.min(0),P.max(0)-Q.max(0)],2));c.done()
