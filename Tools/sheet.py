# sheet.py out.jpg cols width files...: contact sheet of screenshots
import sys
from PIL import Image
o,c,w,f=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4:]
im=[Image.open(x).convert('RGB') for x in f]; im=[i.resize((w,i.height*w//i.width)) for i in im]; h=im[0].height; r=-(-len(im)//c)
S=Image.new('RGB',(c*w,r*h))
for k,i in enumerate(im): S.paste(i,((k%c)*w,(k//c)*h))
S.save(o,quality=88)
