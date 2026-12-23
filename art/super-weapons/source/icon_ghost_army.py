# one ghost in the middle of BOO!, the pacifier just popped out
ART_=os.path.dirname(ROOT)
F_=5;obs=[still(n,'Ghost_BooHoo',F_,I4) for n in('Pram_Mesh','GhostFace_Mesh','Blankie_1')]
with D.libraries.load(ART_+'/last-weapons/roof-tower.blend') as (x,y):y.objects=[n for n in x.objects if n in('Baby_Riptide','Baby_Riptide_Rig')]
for o in y.objects:S.collection.objects.link(o);o.hide_render=True
O.update({o.name.split('.')[0]:o for o in y.objects});a=O['GhostPram_Rig'];B_=a.pose.bones['seat'].matrix@a.data.bones['seat'].matrix_local.inverted();h=a.data.bones['seat'].head_local.copy();obs.append(still('Baby_Riptide','Baby_Suck',9,B_@Matrix.Translation(h)@Matrix.Scale(7.3,4)));az,el=28,5
