for g,p in wheels.items():
 if g not in ['Wheel_FR','Wheel_FL']:continue
 for angle in range(0,31,5):
  hits=set()
  for a in [-angle,angle]:
   turnq=Q(Z,radians(a))
   for w0 in groups[g][:2]:
    ww=BVHTree.FromPolygons([p+turnq@(v.co-p) for v in w0.data.vertices],[f.vertices[:] for f in w0.data.polygons])
    for ix,o in enumerate(oo):
     if o in w:continue
     b=bb[ix]
     if (max(abs(b[0][0]),abs(b[0][1]))<.29) or b[1][0]>-.31 or b[2][0]>1.04:continue
     if ww.overlap(bv[ix]):hits.add(o.name)
  print('SWEEP',angle,hits)
