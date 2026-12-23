# Atlas of the smoothie, in units of 1/4096 like the shared kit, painted at 2048 x 2048. name: (x, y, w, h), origin top left
# swatches: (bottom, top, roughness, metallic)
SW={'pink':('f0588f','ff9dc0',.18,0),'pinkdk':('c9306e','f0588f',.2,0),'pinklt':('ff9dc0','ffd3e2',.2,0),'cream':('ffe3cf','fffaf2',.4,0),'white':('e9eef5','ffffff',.3,0),'glass':('bfe6f0','ffffff',.05,0),'navy':('0e2340','1f3f66',.4,0),'ink':('0a1424','16263e',.5,0),
 'gold':('c98a12','ffd24a',.25,.9),'coral':('e2453a','ff7f5c',.3,0),'cherry':('8f0d22','ff3347',.08,0),'yellow':('f2a90f','ffe04f',.35,0),'orange':('e8740d','ffb03a',.35,0),'green':('2f8f35','8edb4c',.4,0),'teal':('0d8f88','4fdccb',.3,0),'mint':('6fcdbb','c9f5e6',.28,0)}
R={k:((i%16)*256,0,256,384) for i,k in enumerate(SW)}
R.update({'goo':(0,384,2048,1024),'swirl':(2048,384,1024,1024),'lemon':(3072,384,1024,1024),'brand':(0,1408,2048,512),'full':(2048,1408,1024,512),'spf':(3072,1408,512,512),'flop':(3584,1408,512,512),'umbrella':(0,1920,1024,1024),'stripes':(1024,1920,1024,1024),'kiwi':(2048,1920,1024,1024),'puddle':(3072,1920,1024,1024)})
