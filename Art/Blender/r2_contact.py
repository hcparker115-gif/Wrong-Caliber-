"""Contact print from the seven district deck proofs, without reframing them."""
from pathlib import Path
from PIL import Image,ImageOps
root=Path(__file__).resolve().parents[1]/'Renders'
out=Image.new('RGB',(1960,2508),'#282623')
for name,x,y,w,h in [('Gate',12,12,1936,656),('Hotel',12,680,962,633),('Store',986,680,962,633),
                     ('Bank',12,1325,962,633),('Cinema',986,1325,962,633),('Tram',12,1970,1552,526),('Lamp',1576,1970,372,526)]:
    im=Image.open(root/f'R2_{name}_deck.jpg')
    im=ImageOps.contain(im,(w,h),Image.Resampling.LANCZOS)
    out.paste(im,(x+(w-im.width)//2,y+(h-im.height)//2))
out.save(root/'R2_sheet.jpg',quality=95,subsampling=0)
