# sheets.py <shot set> <out.jpg> <name> ...: two across, readable size
import sys
from PIL import Image
st,out,names=sys.argv[1],sys.argv[2],sys.argv[3:]; I=[Image.open(f'Saved/Shots2/{st}/{n}.png').convert('RGB') for n in names]; w=960; h=int(w*I[0].height/I[0].width); S=Image.new('RGB',(2*w,(len(I)+1)//2*h))
for i,x in enumerate(I): S.paste(x.resize((w,h)),(i%2*w,i//2*h))
S.save(out,quality=88)
