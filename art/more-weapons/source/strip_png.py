# Takes everything but the picture out of PNG files (paths, dates, camera names). Pixels are copied untouched. python strip_png.py files...
import sys,struct
KEEP={b'IHDR',b'PLTE',b'tRNS',b'gAMA',b'cHRM',b'sRGB',b'iCCP',b'IDAT',b'IEND'}
for f in sys.argv[1:]:
 d=open(f,'rb').read();assert d[:8]==b'\x89PNG\r\n\x1a\n',f;o=[d[:8]];i=8;gone=0
 while i<len(d):
  n=struct.unpack('>I',d[i:i+4])[0];k=d[i+4:i+8];c=d[i:i+12+n];i+=12+n
  if k in KEEP:o.append(c)
  else:gone+=1
 if gone:open(f,'wb').write(b''.join(o))
