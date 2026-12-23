# shot.py <scene> [percent] [samples] [out]: pictures on the real coast map, with the stage, the crowd and the enemies of new-enemies. Reads shots/<scene>.py of this folder. The map is only read
import os,sys
MINE=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));THEIRS=os.path.dirname(MINE)+'/new-enemies';__file__=THEIRS+'/source/shot.py';t=open(__file__).read()
for a,b in(("OUT=ROOT+'/'+","OUT=MINE+'/'+"),("open(SRC+'/shots/","open(MINE+'/source/shots/"),("CUT=ROOT+'/work/","CUT=MINE+'/work/"),("filepath=ROOT+'/work/scene_","filepath=MINE+'/work/scene_"),("cycles.texture_limit_render='512'","cycles.texture_limit_render=os.getenv('TEX','1024')")):
 assert a in t,a;t=t.replace(a,b)
os.makedirs(MINE+'/work',exist_ok=True);exec(t)
