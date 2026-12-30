"""R2 gate v2. Keep all other atlas tiles and UVs where they were."""
def sign_uv(o,keys):
    assert len(keys)==21 and keys.index('district')==8
    count=0
    for data in o.data.uv_layers.active.data:
        u,v=data.uv
        assert not (v<.2 and u>.2), 'Reserved cells already occupied'
        if .6<u<.8 and .6<v<.8:
            # Old cell (3,1) to the final four cells of row 4. Leave 16 px of bleed.
            x=(5*u-3-.04)/.92
            data.uv=((426+1606*x)/2048,v-.6)
            count+=1
    assert count==72,count
    print('DISTRICT loops',count,flush=True)

def sign_maps(wm,name):
    import numpy as np
    from PIL import Image,ImageFont,ImageDraw
    import cv2
    base=wm.ROOT/'Export'/name
    navy='#112937';cream='#fff1ce';yellow='#fbc44f'
    im=Image.new('RGB',(1638,410),navy);p=ImageDraw.Draw(im)
    p.rectangle((29,25,1608,384),outline=cream,width=8)
    p.rectangle((1265,27,1606,382),fill=yellow)
    def glyph(text,box,color,font):
        face=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',360)
        x,y,r,b=face.getbbox(text)
        mask=Image.new('L',(r-x+6,b-y+6))
        ImageDraw.Draw(mask).text((3-x,3-y),text,255,font=face)
        im.paste(color,box,mask.resize((box[2]-box[0],box[3]-box[1]),Image.Resampling.LANCZOS))
    glyph('DISTRICT',(78,81,1212,332),cream,'GILB____')
    glyph('2',(1310,56,1560,354),navy,'impact')
    # Coating, weather and normal response stay at native resolution in the wide island.
    layers=[wm.swatch('district',410,541+i) for i in range(4)]
    for j,t in enumerate(('BaseColor','Roughness','Metallic','Normal')):
        path=str(base/f'T_{name}_{t}.png')
        arr=cv2.imread(path,cv2.IMREAD_UNCHANGED)
        strip=np.concatenate([ls[j] for ls in layers],axis=1)[:,:1638]
        if j==0:
            rough=np.concatenate([ls[1] for ls in layers],axis=1)[:,:1638]
            strip=np.asarray(im,dtype='f')*(1+np.clip((rough-151)/265,-.18,.13))[:,:,None]
            strip[rough>207]=[107,80,54]
        if strip.ndim==3:strip=strip[:,:,::-1]
        arr[1638:,410:]=np.clip(strip+.5,0,255).astype('uint8')
        assert cv2.imwrite(path,arr,[cv2.IMWRITE_PNG_COMPRESSION,2])
        assert np.array_equal(arr,cv2.imread(path,cv2.IMREAD_UNCHANGED))

