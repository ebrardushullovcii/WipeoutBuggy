"""python check.py        measures the finished gauge and duck, see ../check.py"""
import os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));sys.dont_write_bytecode=True
import importlib.util as iu
s=iu.spec_from_file_location('pieces_check',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../check.py'));c=iu.module_from_spec(s);s.loader.exec_module(c);np=c.np
S=c.run('lake-gauge','lake-gauge',{'Lake Gauge':(12000,(4,4,22)),'Lake Gauge Duck':(4000,(3,3,2.5))},['Lake Gauge Solid'],{'Lake Gauge Duck'})
P=S['Lake Gauge'][0];D=S['Lake Gauge Duck'][0];Q=S['Lake Gauge Solid'][0];r=lambda P:np.hypot(P[:,0],P[:,1])
c.ok('foot at most 2.4 m thick where cars hit it',r(Q[Q[:,2]<2.5]).max()<=1.2001,round(2*r(Q[Q[:,2]<2.5]).max(),2))
mid=P[(P[:,2]>1.7)&(P[:,2]<19.)];c.ok('nothing on the ruler reaches past the middle of the swim ring',r(mid).max()<1.19,round(r(mid).max(),2))
c.ok('the duck fits under the board at the full lake',17+D[:,2].max()<20.05-.86,round(17+D[:,2].max(),2));foot=1.3+.18;c.ok('the duck rests on the foot at 1.8 m',1.8+D[:,2].min()>=foot,round(1.8+D[:,2].min(),2));c.done()
