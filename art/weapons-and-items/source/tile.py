import sys;from PIL import Image
d,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]);I=[Image.open(d+'/'+n+'.png').convert('RGB') for n in sys.argv[4:]];w,h=I[0].size
S=Image.new('RGB',(w*cols,h*((len(I)+cols-1)//cols)))
for i,m in enumerate(I):S.paste(m.resize((w,h)),((i%cols)*w,(i//cols)*h))
S.save(d+'/'+out+'.png')
