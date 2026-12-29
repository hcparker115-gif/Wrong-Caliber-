# sheet.py <shot set> <name> ...: six or so screenshots on one sheet, Saved/sheet.png
import sys
from PIL import Image
d='Saved/Shots2/'+sys.argv[1]+'/'; n=sys.argv[2:]; o=Image.new('RGB',(1920,540*((len(n)+1)//2)))
for i,x in enumerate(n): o.paste(Image.open(d+x+'.png').convert('RGB').resize((960,540)),(i%2*960,i//2*540))
o.save('Saved/sheet.png')
