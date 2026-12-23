"""Measures the crater: python check.py        Stops with an error if anything is off."""
import os,sys
OWN=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(OWN,'..'),os.path.join(OWN,'../../map-dam/pieces')]
import check as C,ground
from check import ok
C.MATERIALS|={'Crater earth','Crater top','Crater judges'};S=C.run(OWN,'belly-flop-crater',{'Belly Flop Crater':(8000,(6.1,6.1,1.1)),'Belly Flop Judges':(8000,(8.1,4,2.6))},[])
import numpy as np
P,T=S['Belly Flop Crater'];r=np.hypot(P[:,0],P[:,1]);ok('as wide as the truck is long, 5.72 m, give or take 0.4',abs(np.ptp(P[P[:,2]>0],axis=0)[:2]-5.72).max()<.4,np.ptp(P[P[:,2]>0],axis=0)[:2].round(2));ok('low enough for the truck, whose axles are 0.9 m up',P[:,2].max()<.9,round(P[:,2].max(),2))
J=S['Belly Flop Judges'][0];ok('judges leave room for the truck, 3.62 m wide',abs(J[:,0]).min()>1.81,round(abs(J[:,0]).min(),2))
ground.follows(P,T,.2,ok);ground.lies(2.0,2.86,.12,1.0,ok);C.done()
