"""python check.py        measures the finished gift shop, see ../check.py. The test drives need numba"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(HERE,'..'));sys.dont_write_bytecode=True
import importlib.util as iu
s=iu.spec_from_file_location('pieces_check',os.path.join(HERE,'../check.py'));c=iu.module_from_spec(s);s.loader.exec_module(c);np=c.np
S=c.run('gift-shop','gift-shop',{'Gift Shop':(15000,(10,8,6))},['Gift Shop Solid']);P=S['Gift Shop'];Q=S['Gift Shop Solid']
c.near(P,Q,.65);A=np.radians(np.arange(0,360,15));c.car('Gift Shop',Q,[('from every side',[(-45*np.cos(a),-45*np.sin(a),np.degrees(a)) for a in A],len(A))]);c.done()
