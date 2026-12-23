def parts(f,p):
 if not (0<=f<=6 and 0<=p<=6 and min(f,p)<=2):raise ValueError((f,p))
 a={'01','02','RT'}
 if f>=2:a.add('F2')
 if p>=2:a.add('P2')
 if max(f,p)<3:
  a.add('03')
  if f:a.add('FP' if p else 'F1')
  elif p:a.add('P1')
 if f>=3:
  a.update(['F3', 'F6' if f==6 else 'F35'])
  if 4<=f<=5:a.add('F4')
  if f>=5:a.add('F5')
  if f==5:a.add('FW')
  if p:a.add('PR')
 if p>=3:
  a.update(['P3','P6' if p==6 else 'P35'])
  if 4<=p<=5:a.add('P4')
  if p>=4:a.add('PH')
  if p==5:a.add('P5')
  if p<5:a.add('PF')
  if f:a.add('FR6' if p==6 else 'FR')
 return a
def visible(o,f,p):return o.name.split('_')[0].split(' ')[0] in parts(f,p)
mixes=[(f,p) for f in range(7) for p in range(7) if min(f,p)<=2]
