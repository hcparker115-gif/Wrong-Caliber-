"""Original station enamels and carrier liveries, using the street kit's worn swatches."""
import sys
import r2_maps as r
from r2_maps import wm,fk,np,Image,ImageFont,ImageDraw
import scenery_audit
navy='#142931'; ivory='#f7e4b8'; gold='#ffbb38'; pine='#134535'; tar='#231f1a'; red='#9e301d'
wm.palette.update(dict(blued='292f35 111 185', ocean='346563 149 52', radiogreen='28624c 152 22',
    verdure='1b6144 164 13', saffron='e57824 106 26', scar='91321f 164 39', armour='4b6664 162 28',
    shell='e6ad4c 86 196', tip='204794 114 39', haze='537178 67 121', coal='282522 225 11',
    sail='f1da9d 201 0', cyan='a4ffe3 54 1', signal='ff4725 54 2', tread='393935 180 115'))
r.boards.update({
'warning':('KEEP CLEAR',gold,tar,'impact'),'intake':('FEED',navy,ivory,'impact'),
'auto':('UNATTENDED',ivory,red,'GILB____'),'four':('4  /  .50',navy,ivory,'impact'),
'twin':('2  /  40',red,ivory,'impact'),'station':('12',navy,ivory,'impact'),
'sorted':('SORTED',ivory,pine,'GILB____'),'mostly':('MOSTLY',ivory,pine,'ROCKB'),
'depot':('MUNICIPAL   •   09',navy,ivory,'GILC____'),'guild':('HONEST WEIGHT',pine,ivory,'ROCKB'),
'cal50':('.50',tar,ivory,'impact'),'cal40':('40 mm',tar,ivory,'impact'),'cal9':('9 mm',tar,ivory,'impact'),
'cal12':('12 GA',tar,ivory,'impact'),'oldname':('SOUTH QUAY',navy,ivory,'ROCKB'),
'road':('KEEP LEFT',red,ivory,'impact'),'stopred':('STOP',red,ivory,'impact')})
def paint(k,n):
    if k=='bands':
        im=Image.new('RGB',(n,n),tar); p=ImageDraw.Draw(im)
        for j in range(-1,8):
            a=j*n/6;p.polygon([(a,0),(a+n/12,0),(a-n/24,n),(a-n/8,n)],gold)
        return np.array(im,np.float32)
    if k=='pirate':
        im=Image.fromarray(r.paint('oldname',1536).astype('uint8')).convert('RGB')
        p=ImageDraw.Draw(im); rng=np.random.default_rng(815)
        for j in range(90):
            y=round(235+j*11+rng.uniform(-16,16))
            p.line((int(rng.integers(60,200)),y+86,int(rng.integers(1330,1510)),y-95),rng.choice(['#852812','#9f311c','#922811']),int(rng.integers(12,43)))
        for j,c in enumerate('FREE DELIVERY'):
            x=137+j*98
            size=int(rng.uniform(245,295))
            f=ImageFont.truetype('C:/Windows/Fonts/impact.ttf',size)
            mask=Image.new('L',(340,350));ImageDraw.Draw(mask).text((170,170),c,255,font=f,anchor='mm')
            mask=mask.rotate(float(rng.uniform(-10,11))).resize((188,1150))
            im.paste(ivory,(x-38,int(205-j*9+rng.uniform(-47,47))),mask)
        return np.asarray(im.resize((n,n),Image.Resampling.LANCZOS),np.float32)
    return r.paint(k,n)
fk.artwork=paint
if __name__=='__main__':
    name,*ks=sys.argv[1:]
    wm.keys[name]=ks
    wm.bake(name)
    scenery_audit.maps(name)
