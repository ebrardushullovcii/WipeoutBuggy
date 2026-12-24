"""Where the ship is. The same numbers as in source/build.py, so that every plank lies on the deck that stops the cars."""
from drain_kit import *
STERN=R.STERN;DECK=R.DECK;TURN=float(R.line(R.L)[2]);MID=np.array([float(k) for k in R.line(STERN)[:2]])
def beam(l):l=np.asarray(l,float);return 64+46*ease(0,46,l)-70*ease(230,330,l)
_L=np.r_[np.arange(0,150,3.),np.arange(150,331,10.)];_Z=np.array([float(R.grade(STERN+l)) if l<R.L+55-STERN else DECK for l in _L])-.2      # the plain deck's rows: straight in between
def deck_z(l,v=0.):
 """Height of the deck, l metres from the stern and v metres to the right."""
 l,v=np.asarray(l,float),np.abs(np.asarray(v,float));z=np.interp(l,_L,_Z);return z-np.where(v<40,.011*np.maximum(v-6,0),.374)
def ship(l,v,z):return V((float(MID[0]+l*cos(TURN)+v*sin(TURN)),float(MID[1]+l*sin(TURN)-v*cos(TURN)),float(z)))
def frame(l,v,z=None,turn=0.):
 """+Y to the bow, +X to starboard."""
 return Matrix.Translation(ship(l,v,deck_z(l,v) if z is None else z))@rot('Z',degrees(TURN)-90+turn)
