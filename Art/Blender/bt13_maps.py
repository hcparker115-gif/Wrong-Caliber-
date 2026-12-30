"""Local paint, enamels and cartography. Use the same four-channel bake as G12."""
from g12_maps import *
import cv2
wm.palette.update(dict(steel='95938a 100 218',patina='635d55 164 109',oxide='79462b 204 37',
    shadow='100f0f 221 0',deck='777572 129 147',peacock='217876 152 30', port='e32e12 68 2',
    stbd='35ec94 69 2',twilight='456574 50 119',oilskin='eeb133 201 0',denim='335365 217 0',
    sailcloth='f0e5c7 220 0',claret='aa3224 215 0',sea='31716e 216 0'))
r.boards.update({
'charts':('CHART ROOM',navy,ivory,'GILB____'),'cable':('CABLES',ivory,red,'impact'),
'deckno':('02',navy,gold,'impact'),'brname':('B R E A K W A T E R',navy,ivory,'ROCKB'),
'view':('PLEASE DO NOT LEAN ON THE VIEW.',ivory,navy,'GILB____'),
'watch':('WATCH  /  03',navy,gold,'GILB____')})
def graphic(k,n):
    if k=='nautical':
        im=Image.new('RGB',(512,512),'#e7ce98');pen=ImageDraw.Draw(im)
        for i in range(0,512,32):
            pen.line((i,0,i,512),'#ad9d7e',2);pen.line((0,i,512,i),'#ad9d7e',2)
        pen.polygon([(0,50),(184,90),(162,160),(230,210),(150,290),(63,283),(0,462)],'#758f81')
        pen.line([(100,440),(258,355),(313,144),(432,90)],red,6)
        for x,y in [(100,440),(258,355),(313,144),(432,90)]:pen.ellipse((x-10,y-10,x+10,y+10),outline=red,width=3)
        for t in (25,43):pen.ellipse((415-t,411-t,415+t,411+t),outline=navy,width=2)
        for j in range(8):
            a=np.pi/4*j;pen.line((415,411,415+58*np.cos(a),411+58*np.sin(a)),navy,3)
        return np.asarray(im.resize((n,n)),np.float32)
    return paint(k,n)
fk.artwork=graphic
def bake(name,ks):
    wm.keys[name]=ks
    wm.bake(name)
    if 'brname' in ks:
        # Reserve the bottom row for the two long boards, sharing only their wear pattern.
        path=wm.ROOT/'Export'/name
        g=int(np.ceil(np.sqrt(len(ks))));h=2048-2048*(g-1)//g
        for ch in ('BaseColor','Roughness','Metallic','Normal'):
            p=str(path/f'T_{name}_{ch}.png');a=cv2.imread(p,-1)
            strip=a[-h:].copy()
            for j,k in enumerate(('brname','view')):
                top=-h+j*(h//2);height=h//2
                if ch=='BaseColor':
                    im=Image.new('RGB',(2048,height),navy if j==0 else ivory);pen=ImageDraw.Draw(im)
                    txt,bg,fg,font=r.boards[k]
                    pen.rectangle((21,12,2026,height-13),outline=gold if j==0 else navy,width=4)
                    f=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',230)
                    x,y,u,v=f.getbbox(txt);mask=Image.new('L',(u-x+8,v-y+8))
                    ImageDraw.Draw(mask).text((4-x,4-y),txt,255,font=f)
                    margin=38 if not j else 50
                    im.paste(fg,(84,margin,1964,height-margin),mask.resize((1880,height-margin*2),Image.Resampling.LANCZOS))
                    rng=np.random.default_rng(124+j)
                    wear=rng.normal(0,6,(height,2048,1))
                    pix=np.asarray(im,dtype='f')[:,:,::-1]+wear
                    pix[wear[:,:,0]>17]=[33,55,88]
                    a[2048+top:2048+top+height]=np.clip(pix,0,255).astype('uint8')
                else:
                    # Tile a native worn enamel swatch horizontally at its original density.
                    i=ks.index('brname');cell=strip[:,(i%g)*2048//g:(i%g+1)*2048//g]
                    a[2048+top:2048+top+height]=np.concatenate([cell]*(g+1),axis=1)[:height,:2048]
            assert cv2.imwrite(p,a,[cv2.IMWRITE_PNG_COMPRESSION,2])
    scenery_audit.maps(name)
if __name__=='__main__':bake(sys.argv[1],sys.argv[2:])
